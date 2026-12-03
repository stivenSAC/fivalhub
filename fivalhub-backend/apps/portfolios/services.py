from dataclasses import dataclass
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from django.db import transaction
from django.utils import timezone

from apps.audit.services import log_event
from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import FXRate, HistoricalPrice, Quote
from apps.portfolios.exceptions import InsufficientPositionError, MissingFXRateError
from apps.portfolios.models import Portfolio, PortfolioAsset, PortfolioTransaction

MONEY_QUANT = Decimal("0.01")
PCT_QUANT = Decimal("0.0001")
UNIT_QUANT = Decimal("0.00000001")
HUNDRED = Decimal("100")
ONE = Decimal("1")
ZERO = Decimal("0")


def _q_money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)


def _q_pct(value: Decimal) -> Decimal:
    return value.quantize(PCT_QUANT, rounding=ROUND_HALF_UP)


def _q_unit(value: Decimal) -> Decimal:
    return value.quantize(UNIT_QUANT, rounding=ROUND_HALF_UP)


@dataclass
class _AssetAccumulator:
    quantity: Decimal = ZERO
    average_cost: Decimal = ZERO
    invested_amount: Decimal = ZERO
    realized_pnl: Decimal = ZERO


def resolve_fx_rate(
    *,
    from_currency: str,
    to_currency: str,
    as_of: datetime | None = None,
) -> Decimal | None:
    src = from_currency.upper()
    dst = to_currency.upper()
    if src == dst:
        return ONE

    direct_qs = FXRate.objects.filter(base_currency=src, quote_currency=dst)
    inverse_qs = FXRate.objects.filter(base_currency=dst, quote_currency=src)

    if as_of is not None:
        direct = direct_qs.filter(timestamp__lte=as_of).order_by("-timestamp").first()
        if direct is not None and direct.rate > ZERO:
            return _q_unit(direct.rate)
        inverse = inverse_qs.filter(timestamp__lte=as_of).order_by("-timestamp").first()
        if inverse is not None and inverse.rate > ZERO:
            return _q_unit(ONE / inverse.rate)

    direct_latest = direct_qs.order_by("-timestamp").first()
    if direct_latest is not None and direct_latest.rate > ZERO:
        return _q_unit(direct_latest.rate)

    inverse_latest = inverse_qs.order_by("-timestamp").first()
    if inverse_latest is not None and inverse_latest.rate > ZERO:
        return _q_unit(ONE / inverse_latest.rate)

    return None


def _apply_transaction_to_accumulator(
    state: _AssetAccumulator,
    tx: PortfolioTransaction,
) -> _AssetAccumulator:
    fx = tx.exchange_rate_to_base
    tx_type = tx.transaction_type

    if tx_type == PortfolioTransaction.TransactionType.BUY:
        cost_base = (tx.quantity * tx.unit_price + tx.commission) * fx
        new_qty = state.quantity + tx.quantity
        new_invested = state.invested_amount + cost_base
        new_avg = new_invested / new_qty if new_qty > ZERO else ZERO
        return _AssetAccumulator(
            quantity=new_qty,
            average_cost=new_avg,
            invested_amount=new_invested,
            realized_pnl=state.realized_pnl,
        )

    if tx_type == PortfolioTransaction.TransactionType.SELL:
        if tx.quantity > state.quantity:
            raise InsufficientPositionError(
                f"Cannot sell {tx.quantity} units; only {state.quantity} available."
            )
        proceeds_base = (tx.quantity * tx.unit_price - tx.commission) * fx
        cost_basis_sold = state.average_cost * tx.quantity
        realized_delta = proceeds_base - cost_basis_sold
        new_qty = state.quantity - tx.quantity
        if new_qty == ZERO:
            new_invested = ZERO
            new_avg = ZERO
        else:
            new_invested = max(ZERO, state.invested_amount - cost_basis_sold)
            new_avg = state.average_cost
        return _AssetAccumulator(
            quantity=new_qty,
            average_cost=new_avg,
            invested_amount=new_invested,
            realized_pnl=state.realized_pnl + realized_delta,
        )

    if tx_type == PortfolioTransaction.TransactionType.DIVIDEND:
        gross = (tx.quantity * tx.unit_price) if tx.quantity > ZERO else tx.unit_price
        div_base = (gross - tx.commission) * fx
        return _AssetAccumulator(
            quantity=state.quantity,
            average_cost=state.average_cost,
            invested_amount=state.invested_amount,
            realized_pnl=state.realized_pnl + div_base,
        )

    if tx_type == PortfolioTransaction.TransactionType.SPLIT_ADJUSTMENT:
        ratio = tx.quantity
        if ratio <= ZERO or state.quantity == ZERO:
            return state
        new_qty = state.quantity * ratio
        new_avg = state.average_cost / ratio
        return _AssetAccumulator(
            quantity=new_qty,
            average_cost=new_avg,
            invested_amount=state.invested_amount,
            realized_pnl=state.realized_pnl,
        )

    return state


@transaction.atomic
def create_portfolio(
    *,
    owner,
    name: str,
    portfolio_type: str,
    base_currency: str = "USD",
    initial_cash: Decimal = ZERO,
    description: str = "",
    benchmark_instrument: Instrument | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> Portfolio:
    portfolio = Portfolio.objects.create(
        owner=owner,
        name=name,
        portfolio_type=portfolio_type,
        base_currency=base_currency.upper(),
        initial_cash=_q_money(initial_cash),
        description=description,
        benchmark_instrument=benchmark_instrument,
    )
    log_event(
        user=owner,
        action="PORTFOLIO_CREATED",
        ip_address=ip_address,
        user_agent=user_agent,
        payload={
            "portfolio_id": str(portfolio.id),
            "portfolio_type": portfolio.portfolio_type,
            "base_currency": portfolio.base_currency,
        },
    )
    return portfolio


@transaction.atomic
def update_portfolio(
    *,
    portfolio: Portfolio,
    name: str | None = None,
    description: str | None = None,
    benchmark_instrument: Instrument | None = None,
    benchmark_set: bool = False,
) -> Portfolio:
    locked = Portfolio.objects.select_for_update().get(pk=portfolio.pk)
    if name is not None:
        locked.name = name
    if description is not None:
        locked.description = description
    if benchmark_set:
        locked.benchmark_instrument = benchmark_instrument
    locked.save()
    return locked


@transaction.atomic
def soft_delete_portfolio(
    *,
    portfolio: Portfolio,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> None:
    locked = Portfolio.objects.select_for_update().get(pk=portfolio.pk)
    locked.is_active = False
    locked.save(update_fields=["is_active", "updated_at"])
    log_event(
        user=locked.owner,
        action="PORTFOLIO_DELETED",
        ip_address=ip_address,
        user_agent=user_agent,
        payload={
            "portfolio_id": str(locked.id),
            "portfolio_type": locked.portfolio_type,
        },
    )


@transaction.atomic
def rebuild_portfolio_assets(*, portfolio: Portfolio) -> list[PortfolioAsset]:
    locked = Portfolio.objects.select_for_update().get(pk=portfolio.pk)
    txs = (
        locked.transactions.filter(instrument__isnull=False)
        .select_related("instrument")
        .order_by("transaction_date", "created_at", "id")
    )

    states: dict[UUID, _AssetAccumulator] = {}
    for tx in txs:
        inst_id = tx.instrument_id
        current = states.get(inst_id, _AssetAccumulator())
        states[inst_id] = _apply_transaction_to_accumulator(current, tx)

    locked.assets.all().delete()
    created: list[PortfolioAsset] = []
    for inst_id, acc in states.items():
        created.append(
            PortfolioAsset.objects.create(
                portfolio=locked,
                instrument_id=inst_id,
                quantity=_q_unit(acc.quantity),
                average_cost=_q_unit(acc.average_cost),
                invested_amount=_q_money(acc.invested_amount),
                realized_pnl=_q_money(acc.realized_pnl),
            )
        )
    return created


@transaction.atomic
def register_transaction(
    *,
    portfolio: Portfolio,
    transaction_type: str,
    transaction_date: datetime,
    instrument: Instrument | None = None,
    quantity: Decimal = ZERO,
    unit_price: Decimal = ZERO,
    currency: str | None = None,
    commission: Decimal = ZERO,
    exchange_rate_to_base: Decimal | None = None,
    notes: str = "",
) -> PortfolioTransaction:
    locked = Portfolio.objects.select_for_update().get(pk=portfolio.pk)
    tx_currency = (currency or (instrument.currency if instrument else locked.base_currency)).upper()

    if exchange_rate_to_base is None:
        resolved_fx = resolve_fx_rate(
            from_currency=tx_currency,
            to_currency=locked.base_currency,
            as_of=transaction_date,
        )
        if resolved_fx is None:
            raise MissingFXRateError(
                f"No FXRate found for {tx_currency}/{locked.base_currency}; provide exchange_rate_to_base."
            )
        fx = resolved_fx
    else:
        fx = _q_unit(exchange_rate_to_base)

    tx = PortfolioTransaction.objects.create(
        portfolio=locked,
        instrument=instrument,
        transaction_type=transaction_type,
        quantity=_q_unit(quantity),
        unit_price=_q_unit(unit_price),
        currency=tx_currency,
        commission=_q_money(commission),
        exchange_rate_to_base=fx,
        transaction_date=transaction_date,
        notes=notes,
    )

    if instrument is not None:
        # Check if this transaction is out-of-order relative to prior instrument txs
        has_later_tx = locked.transactions.filter(
            instrument=instrument,
            transaction_date__gt=transaction_date,
        ).exists()
        if has_later_tx:
            rebuild_portfolio_assets(portfolio=locked)
        else:
            asset = PortfolioAsset.objects.filter(
                portfolio=locked, instrument=instrument
            ).first()
            current_state = (
                _AssetAccumulator(
                    quantity=asset.quantity,
                    average_cost=asset.average_cost,
                    invested_amount=asset.invested_amount,
                    realized_pnl=asset.realized_pnl,
                )
                if asset
                else _AssetAccumulator()
            )
            next_state = _apply_transaction_to_accumulator(current_state, tx)
            PortfolioAsset.objects.update_or_create(
                portfolio=locked,
                instrument=instrument,
                defaults={
                    "quantity": _q_unit(next_state.quantity),
                    "average_cost": _q_unit(next_state.average_cost),
                    "invested_amount": _q_money(next_state.invested_amount),
                    "realized_pnl": _q_money(next_state.realized_pnl),
                },
            )

    return tx


def calculate_portfolio_cash_balance(*, portfolio: Portfolio) -> Decimal:
    cash = portfolio.initial_cash
    for tx in portfolio.transactions.all().order_by("transaction_date", "created_at", "id"):
        fx = tx.exchange_rate_to_base
        t = tx.transaction_type
        if t == PortfolioTransaction.TransactionType.DEPOSIT:
            amount = tx.unit_price if tx.quantity == ZERO else (tx.quantity * tx.unit_price)
            cash += (amount - tx.commission) * fx
        elif t == PortfolioTransaction.TransactionType.WITHDRAWAL:
            amount = tx.unit_price if tx.quantity == ZERO else (tx.quantity * tx.unit_price)
            cash -= (amount + tx.commission) * fx
        elif t == PortfolioTransaction.TransactionType.FEE:
            amount = tx.unit_price if tx.quantity == ZERO else (tx.quantity * tx.unit_price)
            cash -= (amount + tx.commission) * fx
        elif t == PortfolioTransaction.TransactionType.BUY:
            cash -= (tx.quantity * tx.unit_price + tx.commission) * fx
        elif t == PortfolioTransaction.TransactionType.SELL:
            cash += (tx.quantity * tx.unit_price - tx.commission) * fx
        elif t == PortfolioTransaction.TransactionType.DIVIDEND:
            gross = (tx.quantity * tx.unit_price) if tx.quantity > ZERO else tx.unit_price
            cash += (gross - tx.commission) * fx
    return _q_money(cash)


def _get_latest_price_for_instrument(
    instrument: Instrument,
) -> tuple[Decimal | None, str, str | None, datetime | None]:
    quote = (
        Quote.objects.filter(
            instrument=instrument,
            validation_status=Quote.ValidationStatus.VALID,
        )
        .order_by("-market_timestamp")
        .first()
    )
    if quote is not None:
        return quote.price, quote.currency, quote.data_status, quote.market_timestamp

    hist = (
        HistoricalPrice.objects.filter(instrument=instrument)
        .order_by("-timestamp")
        .first()
    )
    if hist is not None:
        return hist.close, instrument.currency, Quote.DataStatus.EOD, hist.timestamp

    return None, instrument.currency, None, None


def _get_primary_ticker(instrument: Instrument) -> str:
    ident = (
        InstrumentIdentifier.objects.filter(
            instrument=instrument,
            identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
        )
        .order_by("created_at")
        .first()
    )
    return ident.identifier_value if ident else instrument.slug.upper()


def get_portfolio_positions(*, portfolio: Portfolio) -> list[dict]:
    assets = portfolio.assets.select_related("instrument").order_by("instrument__name")
    positions: list[dict] = []

    for asset in assets:
        if asset.quantity <= ZERO and asset.realized_pnl == ZERO:
            continue

        inst = asset.instrument
        raw_price, quote_currency, data_status, price_ts = _get_latest_price_for_instrument(inst)
        fx_rate = resolve_fx_rate(
            from_currency=quote_currency,
            to_currency=portfolio.base_currency,
        )

        market_price_base: Decimal | None = None
        market_value: Decimal | None = None
        unrealized_pnl: Decimal | None = None
        unrealized_pnl_pct: Decimal | None = None

        if raw_price is not None and fx_rate is not None:
            market_price_base = _q_unit(raw_price * fx_rate)
            if asset.quantity > ZERO:
                market_value = _q_money(asset.quantity * market_price_base)
                unrealized_pnl = _q_money(market_value - asset.invested_amount)
                if asset.invested_amount > ZERO:
                    unrealized_pnl_pct = _q_pct((unrealized_pnl / asset.invested_amount) * HUNDRED)
            else:
                market_value = _q_money(ZERO)
                unrealized_pnl = _q_money(ZERO)
                unrealized_pnl_pct = _q_pct(ZERO)

        positions.append(
            {
                "instrument_id": str(inst.id),
                "instrument_slug": inst.slug,
                "instrument_name": inst.name,
                "instrument_type": inst.instrument_type,
                "ticker": _get_primary_ticker(inst),
                "instrument_currency": inst.currency,
                "quantity": _q_unit(asset.quantity),
                "average_cost": _q_unit(asset.average_cost),
                "invested_amount": _q_money(asset.invested_amount),
                "realized_pnl": _q_money(asset.realized_pnl),
                "current_price": _q_unit(raw_price) if raw_price is not None else None,
                "fx_rate_to_base": _q_unit(fx_rate) if fx_rate is not None else None,
                "market_price_base": market_price_base,
                "market_value": market_value,
                "unrealized_pnl": unrealized_pnl,
                "unrealized_pnl_percent": unrealized_pnl_pct,
                "data_status": data_status,
                "price_timestamp": price_ts,
            }
        )

    return positions


def get_portfolio_performance(*, portfolio: Portfolio) -> dict:
    positions = get_portfolio_positions(portfolio=portfolio)
    cash_balance = calculate_portfolio_cash_balance(portfolio=portfolio)

    total_invested = ZERO
    holdings_market_value = ZERO
    total_unrealized = ZERO
    total_realized = ZERO

    for pos in positions:
        total_invested += pos["invested_amount"]
        total_realized += pos["realized_pnl"]
        if pos["market_value"] is not None:
            holdings_market_value += pos["market_value"]
        else:
            holdings_market_value += pos["invested_amount"]
        if pos["unrealized_pnl"] is not None:
            total_unrealized += pos["unrealized_pnl"]

    total_value = cash_balance + holdings_market_value
    total_pnl = total_realized + total_unrealized
    denom = total_invested if total_invested > ZERO else portfolio.initial_cash
    total_return_percent = (
        _q_pct((total_pnl / denom) * HUNDRED) if denom > ZERO else _q_pct(ZERO)
    )

    # Build time series from daily HistoricalPrice of held instruments & benchmark
    series: list[dict] = []
    held_ids = [UUID(p["instrument_id"]) for p in positions if p["quantity"] > ZERO]
    qty_by_inst = {UUID(p["instrument_id"]): p["quantity"] for p in positions if p["quantity"] > ZERO}
    fx_by_inst = {
        UUID(p["instrument_id"]): (p["fx_rate_to_base"] or ONE)
        for p in positions
        if p["quantity"] > ZERO
    }

    hist_rows = (
        HistoricalPrice.objects.filter(
            instrument_id__in=held_ids,
            interval=HistoricalPrice.Interval.D1,
        )
        .order_by("timestamp")
        .values("instrument_id", "timestamp", "close")
    )

    prices_by_date: dict[str, dict[UUID, Decimal]] = {}
    for row in hist_rows:
        day = row["timestamp"].strftime("%Y-%m-%d")
        prices_by_date.setdefault(day, {})[row["instrument_id"]] = row["close"]

    bench_by_date: dict[str, Decimal] = {}
    if portfolio.benchmark_instrument_id:
        bench_rows = (
            HistoricalPrice.objects.filter(
                instrument_id=portfolio.benchmark_instrument_id,
                interval=HistoricalPrice.Interval.D1,
            )
            .order_by("timestamp")
            .values("timestamp", "close")
        )
        for row in bench_rows:
            bench_by_date[row["timestamp"].strftime("%Y-%m-%d")] = row["close"]

    all_dates = sorted(set(prices_by_date.keys()) | set(bench_by_date.keys()))
    last_known_price: dict[UUID, Decimal] = {}
    first_portfolio_val: Decimal | None = None
    first_bench_val: Decimal | None = None

    for day in all_dates:
        if day in prices_by_date:
            last_known_price.update(prices_by_date[day])

        day_holdings = ZERO
        for inst_id, qty in qty_by_inst.items():
            px = last_known_price.get(inst_id)
            if px is not None:
                day_holdings += qty * px * fx_by_inst[inst_id]

        day_port_val = cash_balance + day_holdings
        if first_portfolio_val is None and day_port_val > ZERO:
            first_portfolio_val = day_port_val

        port_ret = (
            _q_pct(((day_port_val - first_portfolio_val) / first_portfolio_val) * HUNDRED)
            if first_portfolio_val and first_portfolio_val > ZERO
            else _q_pct(ZERO)
        )

        bench_val = bench_by_date.get(day)
        bench_ret: Decimal | None = None
        if bench_val is not None:
            if first_bench_val is None and bench_val > ZERO:
                first_bench_val = bench_val
            if first_bench_val and first_bench_val > ZERO:
                bench_ret = _q_pct(((bench_val - first_bench_val) / first_bench_val) * HUNDRED)

        series.append(
            {
                "date": day,
                "portfolio_value": _q_money(day_port_val),
                "portfolio_return_percent": port_ret,
                "benchmark_value": _q_money(bench_val) if bench_val is not None else None,
                "benchmark_return_percent": bench_ret,
            }
        )

    if not series:
        today = timezone.now().strftime("%Y-%m-%d")
        series.append(
            {
                "date": today,
                "portfolio_value": _q_money(total_value),
                "portfolio_return_percent": total_return_percent,
                "benchmark_value": None,
                "benchmark_return_percent": None,
            }
        )

    return {
        "portfolio_id": str(portfolio.id),
        "portfolio_type": portfolio.portfolio_type,
        "base_currency": portfolio.base_currency,
        "cash_balance": _q_money(cash_balance),
        "invested_amount": _q_money(total_invested),
        "holdings_market_value": _q_money(holdings_market_value),
        "total_value": _q_money(total_value),
        "unrealized_pnl": _q_money(total_unrealized),
        "realized_pnl": _q_money(total_realized),
        "total_pnl": _q_money(total_pnl),
        "total_return_percent": total_return_percent,
        "benchmark_slug": portfolio.benchmark_instrument.slug if portfolio.benchmark_instrument else None,
        "benchmark_name": portfolio.benchmark_instrument.name if portfolio.benchmark_instrument else None,
        "series": series,
    }


def get_portfolio_allocation(*, portfolio: Portfolio) -> dict:
    positions = get_portfolio_positions(portfolio=portfolio)
    cash_balance = calculate_portfolio_cash_balance(portfolio=portfolio)

    asset_values: list[tuple[str, str, Decimal]] = []
    type_totals: dict[str, Decimal] = {}
    currency_totals: dict[str, Decimal] = {}

    for pos in positions:
        if pos["quantity"] <= ZERO:
            continue
        val = pos["market_value"] if pos["market_value"] is not None else pos["invested_amount"]
        if val <= ZERO:
            continue
        asset_values.append((pos["ticker"], pos["instrument_slug"], val))
        type_totals[pos["instrument_type"]] = type_totals.get(pos["instrument_type"], ZERO) + val
        currency_totals[pos["instrument_currency"]] = (
            currency_totals.get(pos["instrument_currency"], ZERO) + val
        )

    if cash_balance > ZERO:
        asset_values.append(("CASH", "cash", cash_balance))
        type_totals["CASH"] = type_totals.get("CASH", ZERO) + cash_balance
        currency_totals[portfolio.base_currency] = (
            currency_totals.get(portfolio.base_currency, ZERO) + cash_balance
        )

    total = sum((v for _, _, v in asset_values), ZERO)

    def _to_slices(items: list[tuple[str, str | None, Decimal]]) -> list[dict]:
        slices = []
        for label, key, val in sorted(items, key=lambda x: x[2], reverse=True):
            weight = _q_pct((val / total) * HUNDRED) if total > ZERO else _q_pct(ZERO)
            slices.append(
                {
                    "label": label,
                    "key": key or label,
                    "value": _q_money(val),
                    "weight_percent": weight,
                }
            )
        return slices

    return {
        "portfolio_id": str(portfolio.id),
        "base_currency": portfolio.base_currency,
        "total_value": _q_money(total),
        "by_asset": _to_slices([(label, slug, val) for label, slug, val in asset_values]),
        "by_type": _to_slices([(k, k, v) for k, v in type_totals.items()]),
        "by_currency": _to_slices([(k, k, v) for k, v in currency_totals.items()]),
    }
