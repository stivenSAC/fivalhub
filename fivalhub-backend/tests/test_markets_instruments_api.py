from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APIClient

from apps.data_engine.models import DataProvider
from apps.data_engine.services import ensure_default_providers
from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import FXRate, HistoricalPrice, Quote
from apps.markets.models import Exchange, Market


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def seeded_market_data():
    cache.clear()
    ensure_default_providers()
    finnhub = DataProvider.objects.get(code="finnhub")
    frankfurter = DataProvider.objects.get(code="frankfurter")

    us_market = Market.objects.create(
        name="United States Equities",
        code="US",
        country_code="US",
        timezone="America/New_York",
        currency="USD",
    )
    nasdaq = Exchange.objects.create(
        market=us_market,
        name="NASDAQ",
        mic_code="XNAS",
        timezone="America/New_York",
    )

    aapl = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Apple Inc.",
        slug="apple-inc",
        description="Consumer technology company",
        country_code="US",
        currency="USD",
    )
    InstrumentIdentifier.objects.create(
        instrument=aapl,
        identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
        identifier_value="AAPL",
        exchange=nasdaq,
        provider=finnhub,
    )

    btc = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.CRYPTO,
        name="Bitcoin",
        slug="bitcoin",
        country_code="",
        currency="USD",
    )
    InstrumentIdentifier.objects.create(
        instrument=btc,
        identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
        identifier_value="BTC",
    )

    now = datetime.now(tz=timezone.utc)
    Quote.objects.create(
        instrument=aapl,
        provider=finnhub,
        price=Decimal("228.45000000"),
        currency="USD",
        change=Decimal("3.20000000"),
        change_percent=Decimal("1.4200"),
        market_timestamp=now - timedelta(minutes=5),
        data_status=Quote.DataStatus.DELAYED,
        validation_status=Quote.ValidationStatus.VALID,
    )

    HistoricalPrice.objects.create(
        instrument=aapl,
        provider=finnhub,
        interval=HistoricalPrice.Interval.D1,
        open=Decimal("225.00"),
        high=Decimal("229.00"),
        low=Decimal("224.50"),
        close=Decimal("228.45"),
        volume=Decimal("45000000"),
        timestamp=now - timedelta(days=2),
    )

    FXRate.objects.create(
        base_currency="USD",
        quote_currency="EUR",
        rate=Decimal("0.92150000"),
        timestamp=now,
        provider=frankfurter,
        is_eod=True,
    )

    return {"market": us_market, "exchange": nasdaq, "aapl": aapl, "btc": btc}


@pytest.mark.django_db
def test_markets_exchanges_and_overview_are_public(client, seeded_market_data) -> None:
    markets_res = client.get(reverse("markets-list"))
    assert markets_res.status_code == 200
    assert len(markets_res.json()) == 1
    assert markets_res.json()[0]["code"] == "US"

    exchanges_res = client.get(reverse("exchanges-list"), {"market": "US"})
    assert exchanges_res.status_code == 200
    assert exchanges_res.json()[0]["mic_code"] == "XNAS"

    overview_res = client.get(reverse("markets-overview"))
    assert overview_res.status_code == 200
    body = overview_res.json()
    assert len(body["markets"]) == 1
    assert len(body["featured_instruments"]) == 2
    assert len(body["fx_rates"]) == 1
    assert body["fx_rates"][0]["rate"] == "0.92150000"


@pytest.mark.django_db
def test_instruments_search_filters_and_pagination(client, seeded_market_data) -> None:
    res = client.get(reverse("instruments-list"), {"search": "AAPL", "exchange": "XNAS"})
    assert res.status_code == 200
    data = res.json()
    assert data["count"] == 1
    assert data["results"][0]["slug"] == "apple-inc"
    assert data["results"][0]["ticker"] == "AAPL"
    assert data["results"][0]["exchange_mic"] == "XNAS"

    crypto_res = client.get(reverse("instruments-list"), {"type": "CRYPTO"})
    assert crypto_res.status_code == 200
    assert crypto_res.json()["count"] == 1
    assert crypto_res.json()["results"][0]["slug"] == "bitcoin"


@pytest.mark.django_db
def test_instrument_detail_supports_uuid_and_slug(client, seeded_market_data) -> None:
    aapl = seeded_market_data["aapl"]

    by_slug = client.get(reverse("instruments-detail", kwargs={"id_or_slug": "apple-inc"}))
    assert by_slug.status_code == 200
    assert by_slug.json()["latest_quote"]["price"] == "228.45000000"

    by_uuid = client.get(reverse("instruments-detail", kwargs={"id_or_slug": str(aapl.id)}))
    assert by_uuid.status_code == 200
    assert by_uuid.json()["slug"] == "apple-inc"

    missing = client.get(reverse("instruments-detail", kwargs={"id_or_slug": "does-not-exist"}))
    assert missing.status_code == 404


@pytest.mark.django_db
def test_instrument_quote_and_history_endpoints(client, seeded_market_data) -> None:
    quote_res = client.get(reverse("instruments-quote", kwargs={"id_or_slug": "apple-inc"}))
    assert quote_res.status_code == 200
    assert quote_res.json()["provider_code"] == "finnhub"
    assert quote_res.json()["price"] == "228.45000000"

    no_quote = client.get(reverse("instruments-quote", kwargs={"id_or_slug": "bitcoin"}))
    assert no_quote.status_code == 404

    history_res = client.get(
        reverse("instruments-history", kwargs={"id_or_slug": "apple-inc"}),
        {"interval": "1d", "range": "1M"},
    )
    assert history_res.status_code == 200
    assert len(history_res.json()) == 1
    assert history_res.json()[0]["close"] == "228.45000000"

    bad_interval = client.get(
        reverse("instruments-history", kwargs={"id_or_slug": "apple-inc"}),
        {"interval": "99y"},
    )
    assert bad_interval.status_code == 400
