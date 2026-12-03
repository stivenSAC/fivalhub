from datetime import datetime, timezone as dt_timezone

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.calendar.models import EconomicEvent
from apps.data_engine.models import DataProvider
from apps.instruments.models import Instrument


@pytest.mark.django_db
def test_calendar_events_timezone_conversion_cross_midnight_and_filters() -> None:
    provider = DataProvider.objects.create(
        name="MacroCal",
        code="macrocal",
        category=DataProvider.Category.ECONOMIC,
        base_url="https://macrocal.example.com",
    )
    aapl = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Apple Inc.",
        slug="apple-inc",
        country_code="US",
        currency="USD",
    )

    # Event at 2026-12-03 01:30 UTC:
    # - In America/Bogota (UTC-5): 2026-12-02 20:30:00-05:00
    # - In Europe/Madrid (UTC+1): 2026-12-03 02:30:00+01:00
    EconomicEvent.objects.create(
        country_code="US",
        title="FOMC Minutes Release",
        category=EconomicEvent.Category.CENTRAL_BANK,
        importance=EconomicEvent.Importance.HIGH,
        scheduled_at=datetime(2026, 12, 3, 1, 30, tzinfo=dt_timezone.utc),
        previous_value="4.75%",
        consensus_value="4.50%",
        actual_value="",
        currency="USD",
        source=provider,
    )
    EconomicEvent.objects.create(
        country_code="US",
        title="Apple Q4 Earnings",
        category=EconomicEvent.Category.EARNINGS,
        importance=EconomicEvent.Importance.MEDIUM,
        scheduled_at=datetime(2026, 12, 4, 21, 0, tzinfo=dt_timezone.utc),
        currency="USD",
        source=provider,
        instrument=aapl,
    )

    client = APIClient()

    # Cross-midnight local date filter: 2026-12-02 in America/Bogota MUST include 2026-12-03 01:30 UTC
    bogota_res = client.get(
        reverse("calendar-events"),
        {
            "tz": "America/Bogota",
            "start_date": "2026-12-02",
            "end_date": "2026-12-02",
        },
    )
    assert bogota_res.status_code == 200
    bogota_events = bogota_res.json()
    assert len(bogota_events) == 1
    assert bogota_events[0]["title"] == "FOMC Minutes Release"
    assert bogota_events[0]["scheduled_at_local"] == "2026-12-02T20:30:00-05:00"
    assert bogota_events[0]["timezone"] == "America/Bogota"

    # Same date 2026-12-02 in UTC MUST NOT include 2026-12-03 01:30 UTC
    utc_day_res = client.get(
        reverse("calendar-events"),
        {"tz": "UTC", "start_date": "2026-12-02", "end_date": "2026-12-02"},
    )
    assert utc_day_res.status_code == 200
    assert utc_day_res.json() == []

    # Europe/Madrid conversion
    madrid_res = client.get(
        reverse("calendar-events"),
        {"tz": "Europe/Madrid", "category": "CENTRAL_BANK", "importance": "HIGH"},
    )
    assert madrid_res.status_code == 200
    assert madrid_res.json()[0]["scheduled_at_local"] == "2026-12-03T02:30:00+01:00"

    # Earnings filter exposes instrument_slug
    earnings_res = client.get(reverse("calendar-events"), {"category": "EARNINGS"})
    assert earnings_res.status_code == 200
    assert earnings_res.json()[0]["instrument_slug"] == "apple-inc"

    # Validation errors -> 400
    bad_tz = client.get(reverse("calendar-events"), {"tz": "Mars/Olympus"})
    assert bad_tz.status_code == 400
    assert bad_tz.json()["error"]["code"] == "INVALID_TIMEZONE"
    assert client.get(reverse("calendar-events"), {"start_date": "not-a-date"}).status_code == 400
    assert client.get(reverse("calendar-events"), {"category": "UNKNOWN"}).status_code == 400
    assert client.get(reverse("calendar-events"), {"importance": "EXTREME"}).status_code == 400


@pytest.mark.django_db
def test_openapi_schema_includes_calendar_events_endpoint() -> None:
    client = APIClient()
    res = client.get(reverse("schema"), {"format": "json"})
    assert res.status_code == 200
    assert "/api/v1/calendar/events/" in res.json()["paths"]
