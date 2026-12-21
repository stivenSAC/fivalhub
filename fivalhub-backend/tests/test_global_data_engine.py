from datetime import UTC, datetime
from decimal import Decimal

import httpx
import pytest
from django.core.cache import cache
from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APIClient

from apps.academy.models import Course, GlossaryTerm, Lesson
from apps.brokers.models import Broker
from apps.calendar.models import EconomicEvent
from apps.data_engine.sync_services import (
    discover_and_ingest_symbol,
    sync_top_cryptos,
    upsert_curated_catalog_instruments,
)
from apps.economic_data.models import EconomicIndicator
from apps.instruments.models import Instrument
from apps.market_data.models import HistoricalPrice, Quote
from apps.news.models import NewsSource
from integrations.market_providers.base import ProviderRateLimitError
from integrations.market_providers.coingecko import CoinGeckoProvider
from integrations.market_providers.open_er_api import OpenERAPIProvider
from integrations.market_providers.yahoo_finance import YahooFinanceProvider


def _mock_client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


def test_yahoo_finance_provider_parses_quote_and_history_with_decimal_and_handles_429() -> None:
    now_ts = int(datetime(2026, 12, 20, 20, 0, tzinfo=UTC).timestamp())
    prev_ts = int(datetime(2026, 12, 19, 20, 0, tzinfo=UTC).timestamp())
    chart_payload = {
        "chart": {
            "result": [
                {
                    "meta": {
                        "currency": "USD",
                        "symbol": "^GSPC",
                        "regularMarketPrice": 6050.25,
                        "previousClose": 6000.00,
                        "regularMarketTime": now_ts,
                        "regularMarketVolume": 3500000000,
                    },
                    "timestamp": [prev_ts, now_ts],
                    "indicators": {
                        "quote": [
                            {
                                "open": [5980.0, 6010.0],
                                "high": [6020.0, 6060.5],
                                "low": [5970.0, 5995.0],
                                "close": [6000.0, 6050.25],
                                "volume": [3100000000, 3500000000],
                            }
                        ],
                        "adjclose": [{"adjclose": [6000.0, 6050.25]}],
                    },
                }
            ],
            "error": None,
        }
    }

    adapter = YahooFinanceProvider(
        client=_mock_client(lambda req: httpx.Response(200, json=chart_payload))
    )
    quote, candles = adapter.fetch_quote_and_history("^GSPC")

    assert quote.price == Decimal("6050.25")
    assert quote.currency == "USD"
    assert quote.change == Decimal("50.25000000")
    assert quote.change_percent == Decimal("0.8375")
    assert len(candles) == 2
    assert candles[-1].close == Decimal("6050.25")

    rate_limited = YahooFinanceProvider(
        client=_mock_client(lambda req: httpx.Response(429, json={"error": "too many"}))
    )
    with pytest.raises(ProviderRateLimitError):
        rate_limited.fetch_quote("^GSPC")


def test_open_er_api_provider_parses_latam_fx_rates() -> None:
    payload = {
        "result": "success",
        "time_last_update_unix": 1797811200,
        "base_code": "USD",
        "rates": {"COP": 4385.5, "MXN": 20.12, "EUR": 0.9215},
    }
    adapter = OpenERAPIProvider(
        client=_mock_client(lambda req: httpx.Response(200, json=payload))
    )
    rates = adapter.fetch_latest_rates("USD", ["COP", "MXN", "BRL"])
    by_quote = {r.quote_currency: r.rate for r in rates}
    assert by_quote == {"COP": Decimal("4385.5"), "MXN": Decimal("20.12")}


@pytest.mark.django_db
def test_coingecko_batch_sync_top_cryptos_is_idempotent() -> None:
    now_iso = datetime.now(tz=UTC).isoformat().replace("+00:00", "Z")
    markets_payload = [
        {
            "id": "bitcoin",
            "symbol": "btc",
            "name": "Bitcoin",
            "current_price": 95400.12,
            "price_change_24h": 1250.5,
            "price_change_percentage_24h": 1.328,
            "total_volume": 42000000000,
            "market_cap": 1890000000000,
            "market_cap_rank": 1,
            "last_updated": now_iso,
        },
        {
            "id": "chainlink",
            "symbol": "link",
            "name": "Chainlink",
            "current_price": 24.85,
            "price_change_24h": -0.45,
            "price_change_percentage_24h": -1.78,
            "total_volume": 850000000,
            "market_cap": 15600000000,
            "market_cap_rank": 12,
            "last_updated": now_iso,
        },
    ]

    adapter = CoinGeckoProvider(
        client=_mock_client(lambda req: httpx.Response(200, json=markets_payload))
    )
    first = sync_top_cryptos(per_page=2, adapter=adapter)
    second = sync_top_cryptos(per_page=2, adapter=adapter)

    assert first["processed"] == 2
    assert first["created"] == 2
    assert second["processed"] == 2
    assert second["created"] == 0
    assert Instrument.objects.filter(instrument_type=Instrument.InstrumentType.CRYPTO).count() == 2
    assert Quote.objects.filter(instrument__slug="chainlink").first().price == Decimal("24.85")


@pytest.mark.django_db
def test_curated_catalog_covers_all_asset_classes_and_overview_prioritizes_featured() -> None:
    pairs = upsert_curated_catalog_instruments()
    assert len(pairs) >= 180

    types = set(Instrument.objects.values_list("instrument_type", flat=True))
    assert {"INDEX", "STOCK", "ETF", "REIT", "BOND", "COMMODITY", "FOREX"}.issubset(types)

    client = APIClient()
    res = client.get(reverse("markets-overview"))
    assert res.status_code == 200
    featured_slugs = [item["slug"] for item in res.json()["featured_instruments"]]
    assert featured_slugs[0] == "sp-500-index"
    assert featured_slugs[1] == "nasdaq-100-index"
    assert "apple-inc" in featured_slugs


@pytest.mark.django_db
def test_seed_platform_content_command_is_idempotent() -> None:
    call_command("seed_platform_content")
    first_counts = (
        NewsSource.objects.count(),
        EconomicIndicator.objects.count(),
        EconomicEvent.objects.count(),
        Broker.objects.count(),
        Course.objects.count(),
        Lesson.objects.count(),
        GlossaryTerm.objects.count(),
    )
    call_command("seed_platform_content")
    second_counts = (
        NewsSource.objects.count(),
        EconomicIndicator.objects.count(),
        EconomicEvent.objects.count(),
        Broker.objects.count(),
        Course.objects.count(),
        Lesson.objects.count(),
        GlossaryTerm.objects.count(),
    )
    assert first_counts == second_counts
    assert NewsSource.objects.count() >= 9
    assert EconomicIndicator.objects.count() == 60
    assert EconomicEvent.objects.count() >= 16
    assert Broker.objects.count() >= 12
    assert Course.objects.count() >= 5
    assert Lesson.objects.count() >= 15
    assert GlossaryTerm.objects.count() >= 24


@pytest.mark.django_db
def test_discover_and_ingest_symbol_creates_instrument_quote_and_history() -> None:
    now_ts = int(datetime(2026, 12, 20, 20, 0, tzinfo=UTC).timestamp())

    def handler(req: httpx.Request) -> httpx.Response:
        if "/v1/finance/search" in str(req.url):
            return httpx.Response(
                200,
                json={
                    "quotes": [
                        {
                            "symbol": "RIVN",
                            "shortname": "Rivian Automotive, Inc.",
                            "quoteType": "EQUITY",
                            "exchange": "NMS",
                        }
                    ]
                },
            )
        return httpx.Response(
            200,
            json={
                "chart": {
                    "result": [
                        {
                            "meta": {
                                "currency": "USD",
                                "symbol": "RIVN",
                                "regularMarketPrice": 14.25,
                                "previousClose": 13.80,
                                "regularMarketTime": now_ts,
                            },
                            "timestamp": [now_ts],
                            "indicators": {
                                "quote": [
                                    {
                                        "open": [13.90],
                                        "high": [14.40],
                                        "low": [13.85],
                                        "close": [14.25],
                                        "volume": [18000000],
                                    }
                                ]
                            },
                        }
                    ]
                }
            },
        )

    adapter = YahooFinanceProvider(client=_mock_client(handler))
    inst = discover_and_ingest_symbol("RIVN", adapter=adapter)
    assert inst is not None
    assert inst.instrument_type == Instrument.InstrumentType.STOCK
    assert Quote.objects.filter(instrument=inst).count() == 1
    assert HistoricalPrice.objects.filter(instrument=inst).count() == 1
