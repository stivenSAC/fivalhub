from datetime import datetime, timedelta

from django.core.cache import cache
from django.utils import timezone

from apps.data_engine.services import (
    QUOTE_CACHE_TTL_SECONDS,
    quote_cache_key,
    serialize_quote_for_cache,
)
from apps.instruments.models import Instrument
from apps.market_data.models import FXRate, HistoricalPrice, Quote

DEFAULT_DELAYED_FRESHNESS_SECONDS = 30 * 60
DEFAULT_EOD_FRESHNESS_SECONDS = 48 * 60 * 60


def _apply_freshness_status(payload: dict) -> dict:
    market_ts = datetime.fromisoformat(payload["market_timestamp"])
    age_seconds = (timezone.now() - market_ts).total_seconds()
    status = payload["data_status"]

    if status == Quote.DataStatus.EOD:
        max_age = DEFAULT_EOD_FRESHNESS_SECONDS
    else:
        max_age = DEFAULT_DELAYED_FRESHNESS_SECONDS

    if age_seconds > max_age:
        return {**payload, "data_status": Quote.DataStatus.STALE}
    return payload


def get_latest_quote_for_instrument(instrument: Instrument) -> dict | None:
    """Cache-First read: Redis -> PostgreSQL, degrading to STALE if expired."""
    cached = cache.get(quote_cache_key(instrument.id))
    if cached is not None:
        return _apply_freshness_status(cached)

    quote = (
        Quote.objects.select_related("provider")
        .filter(
            instrument=instrument,
            validation_status=Quote.ValidationStatus.VALID,
        )
        .order_by("-market_timestamp")
        .first()
    )
    if quote is None:
        return None

    payload = serialize_quote_for_cache(quote)
    cache.set(quote_cache_key(instrument.id), payload, timeout=QUOTE_CACHE_TTL_SECONDS)
    return _apply_freshness_status(payload)


def get_historical_prices_for_instrument(
    instrument: Instrument,
    *,
    interval: str = HistoricalPrice.Interval.D1,
    range_key: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
):
    qs = HistoricalPrice.objects.select_related("provider").filter(
        instrument=instrument,
        interval=interval,
    )

    if date_from is None and range_key:
        now = timezone.now()
        range_deltas = {
            "1D": timedelta(days=1),
            "1W": timedelta(days=7),
            "1M": timedelta(days=30),
            "3M": timedelta(days=90),
            "1Y": timedelta(days=365),
            "5Y": timedelta(days=365 * 5),
        }
        delta = range_deltas.get(range_key.upper())
        if delta is not None:
            date_from = now - delta

    if date_from is not None:
        qs = qs.filter(timestamp__gte=date_from)
    if date_to is not None:
        qs = qs.filter(timestamp__lte=date_to)

    return qs.order_by("timestamp")


def get_latest_fx_rate(base_currency: str, quote_currency: str) -> FXRate | None:
    return (
        FXRate.objects.select_related("provider")
        .filter(
            base_currency=base_currency.upper(),
            quote_currency=quote_currency.upper(),
        )
        .order_by("-timestamp")
        .first()
    )
