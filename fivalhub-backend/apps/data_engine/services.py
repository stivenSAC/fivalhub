from contextlib import contextmanager
from datetime import timedelta
from decimal import Decimal

from django.core.cache import cache
from django.db import transaction
from django.utils import timezone

from apps.data_engine.models import DataIngestionJob, DataProvider
from apps.instruments.models import Instrument
from apps.market_data.models import FXRate, HistoricalPrice, Quote
from integrations.market_providers.base import (
    BaseFXProvider,
    BaseMarketProvider,
    NormalizedQuote,
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)

CIRCUIT_BREAKER_THRESHOLD = 3
CIRCUIT_BREAKER_COOLDOWN_SECONDS = 15 * 60
QUOTE_CACHE_TTL_SECONDS = 5 * 60
ANOMALY_JUMP_PERCENT = Decimal("500")
FUTURE_TIMESTAMP_GRACE = timedelta(minutes=5)


def _circuit_open_key(provider_code: str) -> str:
    return f"fivalhub:circuit:open:{provider_code}"


def _circuit_failures_key(provider_code: str) -> str:
    return f"fivalhub:circuit:failures:{provider_code}"


def quote_cache_key(instrument_id) -> str:
    return f"fivalhub:quote:{instrument_id}"


def is_circuit_open(provider_code: str) -> bool:
    return bool(cache.get(_circuit_open_key(provider_code)))


def record_provider_failure(
    provider_code: str,
    *,
    force_open: bool = False,
    threshold: int = CIRCUIT_BREAKER_THRESHOLD,
    cooldown_seconds: int = CIRCUIT_BREAKER_COOLDOWN_SECONDS,
) -> bool:
    if force_open:
        cache.set(_circuit_open_key(provider_code), True, timeout=cooldown_seconds)
        cache.delete(_circuit_failures_key(provider_code))
        return True

    failures = int(cache.get(_circuit_failures_key(provider_code), 0)) + 1
    if failures >= threshold:
        cache.set(_circuit_open_key(provider_code), True, timeout=cooldown_seconds)
        cache.delete(_circuit_failures_key(provider_code))
        return True
    cache.set(_circuit_failures_key(provider_code), failures, timeout=cooldown_seconds)
    return False


def reset_circuit(provider_code: str) -> None:
    cache.delete(_circuit_open_key(provider_code))
    cache.delete(_circuit_failures_key(provider_code))


@contextmanager
def single_flight_lock(lock_key: str, timeout: int = 30):
    """Best-effort distributed lock using Django cache (Redis in production)."""
    full_key = f"fivalhub:lock:{lock_key}"
    acquired = cache.add(full_key, "1", timeout=timeout)
    try:
        yield acquired
    finally:
        if acquired:
            cache.delete(full_key)


def validate_quote(
    normalized: NormalizedQuote,
    *,
    previous_quote: Quote | None = None,
) -> str:
    if normalized.price <= Decimal("0"):
        return Quote.ValidationStatus.REJECTED

    if normalized.market_timestamp > timezone.now() + FUTURE_TIMESTAMP_GRACE:
        return Quote.ValidationStatus.REJECTED

    if previous_quote is not None and previous_quote.price > Decimal("0"):
        delta_pct = (
            abs(normalized.price - previous_quote.price) / previous_quote.price
        ) * Decimal("100")
        if delta_pct > ANOMALY_JUMP_PERCENT:
            return Quote.ValidationStatus.SUSPECT

    return Quote.ValidationStatus.VALID


def serialize_quote_for_cache(quote: Quote) -> dict:
    return {
        "id": str(quote.id),
        "instrument_id": str(quote.instrument_id),
        "provider_code": quote.provider.code,
        "provider_name": quote.provider.name,
        "attribution_text": quote.provider.attribution_text,
        "price": str(quote.price),
        "currency": quote.currency,
        "change": str(quote.change) if quote.change is not None else None,
        "change_percent": (
            str(quote.change_percent) if quote.change_percent is not None else None
        ),
        "volume": str(quote.volume) if quote.volume is not None else None,
        "market_timestamp": quote.market_timestamp.isoformat(),
        "received_timestamp": quote.received_timestamp.isoformat(),
        "data_status": quote.data_status,
        "validation_status": quote.validation_status,
    }


def ingest_quote(
    *,
    instrument: Instrument,
    provider: DataProvider,
    adapter: BaseMarketProvider,
    symbol: str,
) -> Quote | None:
    job = DataIngestionJob.objects.create(
        provider=provider,
        job_type="QUOTE_SYNC",
        status=DataIngestionJob.Status.RUNNING,
        started_at=timezone.now(),
    )

    if is_circuit_open(provider.code):
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = f"Circuit breaker open for provider {provider.code}."
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return None

    try:
        normalized = adapter.fetch_quote(symbol)
    except ProviderRateLimitError as exc:
        record_provider_failure(provider.code, force_open=True)
        job.status = DataIngestionJob.Status.FAILED
        job.records_failed = 1
        job.error_summary = str(exc)
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "records_failed", "error_summary", "finished_at"])
        return None
    except (ProviderUnavailableError, ProviderError) as exc:
        record_provider_failure(provider.code, force_open=False)
        job.status = DataIngestionJob.Status.FAILED
        job.records_failed = 1
        job.error_summary = str(exc)
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "records_failed", "error_summary", "finished_at"])
        return None

    reset_circuit(provider.code)
    previous = (
        Quote.objects.filter(
            instrument=instrument,
            validation_status=Quote.ValidationStatus.VALID,
        )
        .order_by("-market_timestamp")
        .first()
    )
    validation_status = validate_quote(normalized, previous_quote=previous)

    quote = Quote.objects.create(
        instrument=instrument,
        provider=provider,
        price=normalized.price,
        currency=normalized.currency,
        change=normalized.change,
        change_percent=normalized.change_percent,
        volume=normalized.volume,
        market_timestamp=normalized.market_timestamp,
        received_timestamp=timezone.now(),
        data_status=normalized.data_status,
        validation_status=validation_status,
    )

    if validation_status == Quote.ValidationStatus.VALID:
        cache.set(
            quote_cache_key(instrument.id),
            serialize_quote_for_cache(quote),
            timeout=QUOTE_CACHE_TTL_SECONDS,
        )
        job.records_processed = 1
        job.status = DataIngestionJob.Status.SUCCESS
    else:
        job.records_failed = 1
        job.status = DataIngestionJob.Status.PARTIAL
        job.error_summary = f"Quote marked as {validation_status}."

    job.finished_at = timezone.now()
    job.save(
        update_fields=[
            "status",
            "records_processed",
            "records_failed",
            "error_summary",
            "finished_at",
        ]
    )
    return quote


@transaction.atomic
def ingest_history(
    *,
    instrument: Instrument,
    provider: DataProvider,
    adapter: BaseMarketProvider,
    symbol: str,
    interval: str = HistoricalPrice.Interval.D1,
    limit: int = 30,
) -> int:
    job = DataIngestionJob.objects.create(
        provider=provider,
        job_type="HISTORY_SYNC",
        status=DataIngestionJob.Status.RUNNING,
        started_at=timezone.now(),
    )

    if is_circuit_open(provider.code):
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = f"Circuit breaker open for provider {provider.code}."
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return 0

    try:
        candles = adapter.fetch_history(symbol=symbol, interval=interval, limit=limit)
    except ProviderRateLimitError as exc:
        record_provider_failure(provider.code, force_open=True)
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = str(exc)
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return 0
    except (ProviderUnavailableError, ProviderError) as exc:
        record_provider_failure(provider.code, force_open=False)
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = str(exc)
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return 0

    reset_circuit(provider.code)
    processed = 0
    failed = 0
    for candle in candles:
        if candle.close <= Decimal("0") or candle.low > candle.high:
            failed += 1
            continue
        HistoricalPrice.objects.update_or_create(
            instrument=instrument,
            provider=provider,
            interval=candle.interval,
            timestamp=candle.timestamp,
            defaults={
                "open": candle.open,
                "high": candle.high,
                "low": candle.low,
                "close": candle.close,
                "adjusted_close": candle.adjusted_close,
                "volume": candle.volume,
            },
        )
        processed += 1

    job.records_processed = processed
    job.records_failed = failed
    job.status = (
        DataIngestionJob.Status.SUCCESS
        if failed == 0
        else DataIngestionJob.Status.PARTIAL
    )
    job.finished_at = timezone.now()
    job.save(
        update_fields=[
            "status",
            "records_processed",
            "records_failed",
            "finished_at",
        ]
    )
    return processed


@transaction.atomic
def ingest_fx_rates(
    *,
    provider: DataProvider,
    adapter: BaseFXProvider,
    base_currency: str,
    quote_currencies: list[str],
) -> int:
    job = DataIngestionJob.objects.create(
        provider=provider,
        job_type="FX_SYNC",
        status=DataIngestionJob.Status.RUNNING,
        started_at=timezone.now(),
    )

    if is_circuit_open(provider.code):
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = f"Circuit breaker open for provider {provider.code}."
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return 0

    try:
        rates = adapter.fetch_latest_rates(base_currency, quote_currencies)
    except ProviderRateLimitError as exc:
        record_provider_failure(provider.code, force_open=True)
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = str(exc)
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return 0
    except (ProviderUnavailableError, ProviderError) as exc:
        record_provider_failure(provider.code, force_open=False)
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = str(exc)
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return 0

    reset_circuit(provider.code)
    processed = 0
    for item in rates:
        if item.rate <= Decimal("0"):
            continue
        FXRate.objects.update_or_create(
            base_currency=item.base_currency,
            quote_currency=item.quote_currency,
            timestamp=item.timestamp,
            provider=provider,
            defaults={"rate": item.rate, "is_eod": item.is_eod},
        )
        processed += 1

    job.records_processed = processed
    job.status = DataIngestionJob.Status.SUCCESS
    job.finished_at = timezone.now()
    job.save(update_fields=["status", "records_processed", "finished_at"])
    return processed


def ensure_default_providers() -> list[DataProvider]:
    defaults = [
        {
            "code": "finnhub",
            "name": "Finnhub",
            "category": DataProvider.Category.MARKET,
            "base_url": "https://finnhub.io/api/v1",
            "attribution_required": True,
            "attribution_text": "Market data provided by Finnhub",
            "rate_limit_config": {"requests_per_minute": 60},
        },
        {
            "code": "twelvedata",
            "name": "Twelve Data",
            "category": DataProvider.Category.MARKET,
            "base_url": "https://api.twelvedata.com",
            "attribution_required": True,
            "attribution_text": "Historical data by Twelve Data",
            "rate_limit_config": {"requests_per_minute": 8, "requests_per_day": 800},
        },
        {
            "code": "coingecko",
            "name": "CoinGecko",
            "category": DataProvider.Category.CRYPTO,
            "base_url": "https://api.coingecko.com/api/v3",
            "attribution_required": True,
            "attribution_text": "Powered by CoinGecko",
            "rate_limit_config": {"requests_per_minute": 30, "requests_per_month": 10000},
        },
        {
            "code": "frankfurter",
            "name": "Frankfurter (ECB)",
            "category": DataProvider.Category.FX,
            "base_url": "https://api.frankfurter.app",
            "attribution_required": True,
            "attribution_text": "FX rates by European Central Bank via Frankfurter",
            "rate_limit_config": {},
        },
        {
            "code": "sec_edgar",
            "name": "SEC EDGAR",
            "category": DataProvider.Category.MARKET,
            "base_url": "https://data.sec.gov",
            "attribution_required": True,
            "attribution_text": "Official filings via U.S. SEC EDGAR",
            "rate_limit_config": {"requests_per_second": 10},
        },
    ]
    providers: list[DataProvider] = []
    for spec in defaults:
        code = spec.pop("code")
        provider, _ = DataProvider.objects.get_or_create(code=code, defaults=spec)
        providers.append(provider)
    return providers
