from datetime import datetime, timedelta, timezone
from decimal import Decimal

import httpx
import pytest
from django.core.cache import cache

from apps.data_engine.models import DataIngestionJob, DataProvider
from apps.data_engine.services import (
    ensure_default_providers,
    ingest_fx_rates,
    ingest_history,
    ingest_quote,
    is_circuit_open,
    reset_circuit,
    single_flight_lock,
    validate_quote,
)
from apps.instruments.models import Instrument
from apps.market_data.models import FXRate, HistoricalPrice, Quote
from apps.market_data.selectors import get_latest_quote_for_instrument
from integrations.market_providers.base import NormalizedQuote
from integrations.market_providers.coingecko import CoinGeckoProvider
from integrations.market_providers.finnhub import FinnhubProvider
from integrations.market_providers.frankfurter import FrankfurterFXProvider
from integrations.market_providers.twelvedata import TwelveDataProvider


def _mock_client(status_code: int, json_body: dict) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, json=json_body)

    return httpx.Client(transport=httpx.MockTransport(handler))


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.mark.django_db
def test_ensure_default_providers_is_idempotent() -> None:
    first = ensure_default_providers()
    second = ensure_default_providers()
    assert len(first) == 5
    assert len(second) == 5
    assert DataProvider.objects.count() == 5


@pytest.mark.django_db
def test_finnhub_ingest_quote_persists_decimal_and_caches() -> None:
    ensure_default_providers()
    provider = DataProvider.objects.get(code="finnhub")
    instrument = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Apple Inc.",
        slug="apple-inc",
        country_code="US",
        currency="USD",
    )
    now_ts = int(datetime.now(tz=timezone.utc).timestamp())
    adapter = FinnhubProvider(
        api_key="test-key",
        client=_mock_client(
            200,
            {"c": 228.45, "d": 3.21, "dp": 1.4251, "t": now_ts},
        ),
    )

    quote = ingest_quote(
        instrument=instrument,
        provider=provider,
        adapter=adapter,
        symbol="AAPL",
    )

    assert quote is not None
    assert quote.price == Decimal("228.45")
    assert quote.validation_status == Quote.ValidationStatus.VALID
    assert DataIngestionJob.objects.filter(
        provider=provider,
        status=DataIngestionJob.Status.SUCCESS,
        records_processed=1,
    ).exists()

    cached = get_latest_quote_for_instrument(instrument)
    assert cached is not None
    assert cached["price"] == "228.45"
    assert cached["data_status"] == Quote.DataStatus.DELAYED


@pytest.mark.django_db
def test_coingecko_preserves_fractional_crypto_decimal() -> None:
    ensure_default_providers()
    provider = DataProvider.objects.get(code="coingecko")
    instrument = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.CRYPTO,
        name="Micro Token",
        slug="micro-token",
        currency="USD",
    )
    now_ts = int(datetime.now(tz=timezone.utc).timestamp())
    adapter = CoinGeckoProvider(
        client=_mock_client(
            200,
            {
                "micro-token": {
                    "usd": "0.00000001",
                    "usd_24h_change": "4.25",
                    "usd_24h_vol": "123456.78",
                    "last_updated_at": now_ts,
                }
            },
        )
    )

    quote = ingest_quote(
        instrument=instrument,
        provider=provider,
        adapter=adapter,
        symbol="micro-token",
    )
    assert quote is not None
    assert quote.price == Decimal("0.00000001")


@pytest.mark.django_db
def test_circuit_breaker_opens_on_429_and_serves_stale_fallback() -> None:
    ensure_default_providers()
    provider = DataProvider.objects.get(code="finnhub")
    instrument = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Microsoft Corp.",
        slug="microsoft-corp",
        country_code="US",
        currency="USD",
    )
    stale_ts = datetime.now(tz=timezone.utc) - timedelta(hours=2)
    Quote.objects.create(
        instrument=instrument,
        provider=provider,
        price=Decimal("418.90"),
        currency="USD",
        market_timestamp=stale_ts,
        data_status=Quote.DataStatus.DELAYED,
        validation_status=Quote.ValidationStatus.VALID,
    )

    adapter_429 = FinnhubProvider(
        api_key="test-key",
        client=_mock_client(429, {"error": "Rate limit exceeded"}),
    )
    result = ingest_quote(
        instrument=instrument,
        provider=provider,
        adapter=adapter_429,
        symbol="MSFT",
    )
    assert result is None
    assert is_circuit_open("finnhub") is True
    assert DataIngestionJob.objects.filter(
        provider=provider,
        status=DataIngestionJob.Status.FAILED,
    ).exists()

    # Subsequent call is short-circuited without hitting provider
    second = ingest_quote(
        instrument=instrument,
        provider=provider,
        adapter=adapter_429,
        symbol="MSFT",
    )
    assert second is None

    # Cache-first selector degrades gracefully to STALE
    fallback = get_latest_quote_for_instrument(instrument)
    assert fallback is not None
    assert fallback["price"] == "418.90000000"
    assert fallback["data_status"] == Quote.DataStatus.STALE

    reset_circuit("finnhub")
    assert is_circuit_open("finnhub") is False


@pytest.mark.django_db
def test_validate_quote_rejects_negative_future_and_flags_anomaly() -> None:
    now = datetime.now(tz=timezone.utc)

    assert (
        validate_quote(
            NormalizedQuote(price=Decimal("-10"), currency="USD", market_timestamp=now)
        )
        == Quote.ValidationStatus.REJECTED
    )
    assert (
        validate_quote(
            NormalizedQuote(
                price=Decimal("100"),
                currency="USD",
                market_timestamp=now + timedelta(hours=1),
            )
        )
        == Quote.ValidationStatus.REJECTED
    )

    ensure_default_providers()
    provider = DataProvider.objects.get(code="finnhub")
    instrument = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Test Stock",
        slug="test-stock",
        currency="USD",
    )
    prev = Quote.objects.create(
        instrument=instrument,
        provider=provider,
        price=Decimal("100.00"),
        currency="USD",
        market_timestamp=now - timedelta(minutes=5),
    )
    assert (
        validate_quote(
            NormalizedQuote(price=Decimal("800.00"), currency="USD", market_timestamp=now),
            previous_quote=prev,
        )
        == Quote.ValidationStatus.SUSPECT
    )


def test_single_flight_lock_blocks_concurrent_callers() -> None:
    with single_flight_lock("cold-asset", timeout=10) as first_acquired:
        assert first_acquired is True
        with single_flight_lock("cold-asset", timeout=10) as second_acquired:
            assert second_acquired is False

    with single_flight_lock("cold-asset", timeout=10) as reacquired:
        assert reacquired is True


@pytest.mark.django_db
def test_ingest_history_and_fx_rates_are_idempotent() -> None:
    ensure_default_providers()
    td_provider = DataProvider.objects.get(code="twelvedata")
    fx_provider = DataProvider.objects.get(code="frankfurter")
    instrument = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.ETF,
        name="S&P 500 ETF",
        slug="sp500-etf",
        country_code="US",
        currency="USD",
    )

    td_payload = {
        "values": [
            {
                "datetime": "2026-11-18",
                "open": "580.10",
                "high": "585.00",
                "low": "579.00",
                "close": "584.25",
                "volume": "1200000",
            },
            {
                "datetime": "2026-11-19",
                "open": "584.25",
                "high": "588.50",
                "low": "583.00",
                "close": "587.80",
                "volume": "1350000",
            },
        ]
    }
    td_adapter = TwelveDataProvider(api_key="k", client=_mock_client(200, td_payload))
    assert ingest_history(instrument=instrument, provider=td_provider, adapter=td_adapter, symbol="SPY") == 2
    assert ingest_history(instrument=instrument, provider=td_provider, adapter=td_adapter, symbol="SPY") == 2
    assert HistoricalPrice.objects.filter(instrument=instrument).count() == 2

    fx_payload = {"amount": 1.0, "base": "USD", "date": "2026-11-19", "rates": {"EUR": 0.9215, "MXN": 20.15}}
    fx_adapter = FrankfurterFXProvider(client=_mock_client(200, fx_payload))
    assert ingest_fx_rates(provider=fx_provider, adapter=fx_adapter, base_currency="USD", quote_currencies=["EUR", "MXN"]) == 2
    assert ingest_fx_rates(provider=fx_provider, adapter=fx_adapter, base_currency="USD", quote_currencies=["EUR", "MXN"]) == 2
    assert FXRate.objects.count() == 2
    assert FXRate.objects.get(base_currency="USD", quote_currency="EUR").rate == Decimal("0.9215")
