from decimal import ROUND_HALF_UP, Decimal

from apps.instruments.models import InstrumentIdentifier
from apps.instruments.selectors import get_instrument_by_id_or_slug
from apps.market_data.models import HistoricalPrice
from apps.market_data.selectors import (
    get_historical_prices_for_instrument,
    get_latest_quote_for_instrument,
)

HUNDRED = Decimal("100")
PCT_QUANT = Decimal("0.0001")
BASE100_QUANT = Decimal("0.01")


class ComparisonError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def compare_instruments(*, identifiers: list[str], range_key: str = "1M") -> dict:
    resolved = []
    seen_ids = set()

    for raw in identifiers:
        inst = get_instrument_by_id_or_slug(raw)
        if inst is None:
            raise ComparisonError(
                "INSTRUMENT_NOT_FOUND",
                f"Instrument not found: {raw}",
                status_code=404,
            )
        if inst.id in seen_ids:
            raise ComparisonError(
                "DUPLICATE_INSTRUMENT",
                f"Duplicate instrument in comparison: {inst.slug}",
                status_code=400,
            )
        seen_ids.add(inst.id)
        resolved.append(inst)

    currencies = sorted({inst.currency for inst in resolved})
    items = []

    for inst in resolved:
        ticker_obj = next(
            (
                ident
                for ident in inst.identifiers.all()
                if ident.identifier_type == InstrumentIdentifier.IdentifierType.TICKER
            ),
            None,
        )
        quote = get_latest_quote_for_instrument(inst)
        history = list(
            get_historical_prices_for_instrument(
                inst,
                interval=HistoricalPrice.Interval.D1,
                range_key=range_key,
            )
        )

        normalized_series: list[dict] = []
        period_return_percent: Decimal | None = None

        if history and history[0].close > Decimal("0"):
            base_close = history[0].close
            for point in history:
                indexed = ((point.close / base_close) * HUNDRED).quantize(
                    BASE100_QUANT, rounding=ROUND_HALF_UP
                )
                normalized_series.append(
                    {
                        "timestamp": point.timestamp,
                        "close": point.close,
                        "normalized_value": indexed,
                    }
                )
            last_close = history[-1].close
            period_return_percent = (
                ((last_close - base_close) / base_close) * HUNDRED
            ).quantize(PCT_QUANT, rounding=ROUND_HALF_UP)

        items.append(
            {
                "id": inst.id,
                "name": inst.name,
                "slug": inst.slug,
                "instrument_type": inst.instrument_type,
                "currency": inst.currency,
                "country_code": inst.country_code,
                "ticker": ticker_obj.identifier_value if ticker_obj else None,
                "latest_quote": quote,
                "period_return_percent": period_return_percent,
                "normalized_series": normalized_series,
            }
        )

    return {
        "range": range_key,
        "currencies": currencies,
        "mixed_currencies": len(currencies) > 1,
        "instruments": items,
    }


def _resolve_broker(identifier: str):
    from uuid import UUID

    from apps.brokers.models import Broker

    try:
        uid = UUID(str(identifier))
        broker = Broker.objects.filter(id=uid, is_active=True).first()
    except (ValueError, TypeError):
        broker = Broker.objects.filter(slug=identifier, is_active=True).first()

    if broker is None:
        raise ComparisonError(
            "BROKER_NOT_FOUND",
            f"Broker '{identifier}' was not found.",
            status_code=404,
        )
    return broker


def compare_brokers(
    *,
    identifiers: list[str],
    country_code: str | None = None,
) -> dict:
    resolved = []
    seen_ids = set()
    for ident in identifiers:
        broker = _resolve_broker(ident)
        if broker.id in seen_ids:
            continue
        seen_ids.add(broker.id)
        resolved.append(broker)

    if len(resolved) < 2:
        raise ComparisonError(
            "MIN_BROKERS_REQUIRED",
            "At least 2 distinct brokers are required for comparison.",
            status_code=400,
        )

    ccy_filter = country_code.upper() if country_code else None
    lowest_deposit = min(resolved, key=lambda b: b.min_deposit)
    lowest_fx = min(resolved, key=lambda b: b.fx_fee_percent)

    reg_sets = [set(str(r).upper() for r in (b.regulators or [])) for b in resolved]
    common_regulators = sorted(set.intersection(*reg_sets)) if reg_sets else []

    items = []
    for b in resolved:
        supported_upper = [str(c).upper() for c in (b.supported_countries or [])]
        avail = (
            (ccy_filter in supported_upper or b.headquarters_country.upper() == ccy_filter)
            if ccy_filter
            else None
        )
        items.append(
            {
                "id": b.id,
                "name": b.name,
                "slug": b.slug,
                "website": b.website,
                "headquarters_country": b.headquarters_country,
                "supported_countries": b.supported_countries,
                "regulators": b.regulators,
                "supported_assets": b.supported_assets,
                "base_currencies": b.base_currencies,
                "min_deposit": b.min_deposit,
                "min_deposit_currency": b.min_deposit_currency,
                "stock_commission_text": b.stock_commission_text,
                "fx_fee_percent": b.fx_fee_percent,
                "inactivity_fee_text": b.inactivity_fee_text,
                "has_fractional_shares": b.has_fractional_shares,
                "has_demo_account": b.has_demo_account,
                "available_in_country": avail,
            }
        )

    return {
        "country_code": ccy_filter,
        "lowest_min_deposit_slug": lowest_deposit.slug,
        "lowest_fx_fee_slug": lowest_fx.slug,
        "common_regulators": common_regulators,
        "brokers": items,
    }
