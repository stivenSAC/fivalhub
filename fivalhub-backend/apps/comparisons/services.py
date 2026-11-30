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
