from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APIClient

from apps.data_engine.models import DataProvider
from apps.data_engine.services import ensure_default_providers
from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import HistoricalPrice


@pytest.fixture
def client():
    return APIClient()


@pytest.mark.django_db
def test_compare_instruments_base100_and_mixed_currencies(client) -> None:
    cache.clear()
    ensure_default_providers()
    provider = DataProvider.objects.get(code="twelvedata")

    aapl = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Apple Inc.",
        slug="apple-inc",
        country_code="US",
        currency="USD",
    )
    InstrumentIdentifier.objects.create(
        instrument=aapl,
        identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
        identifier_value="AAPL",
    )

    sap = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="SAP SE",
        slug="sap-se",
        country_code="DE",
        currency="EUR",
    )
    InstrumentIdentifier.objects.create(
        instrument=sap,
        identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
        identifier_value="SAP",
    )

    now = datetime.now(tz=timezone.utc)
    # AAPL: 100 -> 120 (+20%)
    HistoricalPrice.objects.create(
        instrument=aapl,
        provider=provider,
        interval=HistoricalPrice.Interval.D1,
        open=Decimal("100"),
        high=Decimal("101"),
        low=Decimal("99"),
        close=Decimal("100"),
        timestamp=now - timedelta(days=5),
    )
    HistoricalPrice.objects.create(
        instrument=aapl,
        provider=provider,
        interval=HistoricalPrice.Interval.D1,
        open=Decimal("119"),
        high=Decimal("121"),
        low=Decimal("118"),
        close=Decimal("120"),
        timestamp=now - timedelta(days=1),
    )

    # SAP: 200 -> 210 (+5%)
    HistoricalPrice.objects.create(
        instrument=sap,
        provider=provider,
        interval=HistoricalPrice.Interval.D1,
        open=Decimal("200"),
        high=Decimal("202"),
        low=Decimal("198"),
        close=Decimal("200"),
        timestamp=now - timedelta(days=5),
    )
    HistoricalPrice.objects.create(
        instrument=sap,
        provider=provider,
        interval=HistoricalPrice.Interval.D1,
        open=Decimal("209"),
        high=Decimal("211"),
        low=Decimal("208"),
        close=Decimal("210"),
        timestamp=now - timedelta(days=1),
    )

    res = client.post(
        reverse("compare-instruments"),
        {"instruments": ["apple-inc", str(sap.id)], "range": "1M"},
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["mixed_currencies"] is True
    assert body["currencies"] == ["EUR", "USD"]
    assert body["instruments"][0]["period_return_percent"] == "20.0000"
    assert body["instruments"][0]["normalized_series"][0]["normalized_value"] == "100.00"
    assert body["instruments"][0]["normalized_series"][1]["normalized_value"] == "120.00"
    assert body["instruments"][1]["period_return_percent"] == "5.0000"


@pytest.mark.django_db
def test_compare_instruments_rejects_duplicates_and_missing(client) -> None:
    aapl = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Apple Inc.",
        slug="apple-inc",
        currency="USD",
    )

    dupe = client.post(
        reverse("compare-instruments"),
        {"instruments": ["apple-inc", str(aapl.id)], "range": "1M"},
        format="json",
    )
    assert dupe.status_code == 400
    assert dupe.json()["error"]["code"] == "DUPLICATE_INSTRUMENT"

    missing = client.post(
        reverse("compare-instruments"),
        {"instruments": ["apple-inc", "non-existent"], "range": "1M"},
        format="json",
    )
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "INSTRUMENT_NOT_FOUND"
