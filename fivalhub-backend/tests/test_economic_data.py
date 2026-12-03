from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APIClient

from apps.data_engine.models import DataIngestionJob, DataProvider
from apps.economic_data.models import EconomicIndicator, EconomicObservation
from apps.economic_data.services import ingest_economic_indicator
from integrations.economic_providers.fred import FREDProvider
from integrations.economic_providers.worldbank import WorldBankProvider
from integrations.market_providers.base import (
    ProviderRateLimitError,
    ProviderUnavailableError,
)


def _mock_response(status_code: int, payload):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = payload
    return resp


def test_fred_adapter_parses_decimal_skips_missing_and_handles_errors() -> None:
    adapter = FREDProvider(api_key="test-key")
    fred_payload = {
        "observations": [
            {"date": "2026-02-01", "value": "3.15", "realtime_start": "2026-03-12"},
            {"date": "2026-01-01", "value": ".", "realtime_start": "2026-02-12"},
            {"date": "2025-12-01", "value": "2.90", "realtime_start": "2026-01-14"},
        ]
    }
    with patch("integrations.economic_providers.fred.requests.get") as mock_get:
        mock_get.return_value = _mock_response(200, fred_payload)
        obs = adapter.fetch_observations(series_code="CPIAUCSL", country_code="US")

    assert len(obs) == 2
    assert obs[0].period_date == date(2025, 12, 1)
    assert obs[0].value == Decimal("2.90")
    assert obs[0].publication_date == date(2026, 1, 14)
    assert obs[1].period_date == date(2026, 2, 1)
    assert obs[1].value == Decimal("3.15")

    with patch("integrations.economic_providers.fred.requests.get") as mock_get:
        mock_get.return_value = _mock_response(429, {})
        with pytest.raises(ProviderRateLimitError):
            adapter.fetch_observations(series_code="CPIAUCSL")

    with patch("integrations.economic_providers.fred.requests.get") as mock_get:
        mock_get.return_value = _mock_response(503, {})
        with pytest.raises(ProviderUnavailableError):
            adapter.fetch_observations(series_code="CPIAUCSL")


def test_worldbank_adapter_parses_v2_json_and_skips_nulls() -> None:
    adapter = WorldBankProvider()
    wb_payload = [
        {"page": 1, "pages": 1, "total": 3},
        [
            {"date": "2025", "value": None},
            {"date": "2024", "value": 2.845},
            {"date": "2023", "value": 2.51},
        ],
    ]
    with patch("integrations.economic_providers.worldbank.requests.get") as mock_get:
        mock_get.return_value = _mock_response(200, wb_payload)
        obs = adapter.fetch_observations(series_code="NY.GDP.MKTP.KD.ZG", country_code="CO")

    assert len(obs) == 2
    assert obs[0].period_date == date(2023, 12, 31)
    assert obs[0].value == Decimal("2.51")
    assert obs[1].period_date == date(2024, 12, 31)
    assert obs[1].value == Decimal("2.845")


@pytest.mark.django_db
def test_economic_ingestion_and_public_api_endpoints() -> None:
    cache.clear()
    fred_provider = DataProvider.objects.create(
        name="FRED",
        code="fred",
        category=DataProvider.Category.ECONOMIC,
        base_url="https://api.stlouisfed.org",
        attribution_text="Federal Reserve Bank of St. Louis (FRED)",
    )
    wb_provider = DataProvider.objects.create(
        name="World Bank",
        code="world_bank",
        category=DataProvider.Category.ECONOMIC,
        base_url="https://api.worldbank.org",
        attribution_text="World Bank Open Data",
    )

    cpi_us = EconomicIndicator.objects.create(
        name="US CPI YoY",
        code="CPIAUCSL",
        country_code="US",
        unit="%",
        frequency=EconomicIndicator.Frequency.MONTHLY,
        source=fred_provider,
        description="Consumer Price Index for All Urban Consumers",
    )
    gdp_co = EconomicIndicator.objects.create(
        name="Colombia GDP Growth",
        code="NY.GDP.MKTP.KD.ZG",
        country_code="CO",
        unit="%",
        frequency=EconomicIndicator.Frequency.ANNUAL,
        source=wb_provider,
    )

    with patch("integrations.economic_providers.fred.requests.get") as mock_get:
        mock_get.return_value = _mock_response(
            200,
            {
                "observations": [
                    {"date": "2026-01-01", "value": "3.00", "realtime_start": "2026-02-12"},
                    {"date": "2026-02-01", "value": "2.85", "realtime_start": "2026-03-12"},
                ]
            },
        )
        count = ingest_economic_indicator(indicator=cpi_us, adapter=FREDProvider(api_key="k"))

    assert count == 2
    assert EconomicObservation.objects.filter(indicator=cpi_us).count() == 2
    assert DataIngestionJob.objects.filter(
        provider=fred_provider, status=DataIngestionJob.Status.SUCCESS
    ).exists()

    with patch("integrations.economic_providers.worldbank.requests.get") as mock_get:
        mock_get.return_value = _mock_response(
            200,
            [{"page": 1}, [{"date": "2024", "value": 1.75}]],
        )
        assert ingest_economic_indicator(indicator=gdp_co, adapter=WorldBankProvider()) == 1

    # Public API (no authentication required)
    client = APIClient()

    countries_res = client.get(reverse("economy-countries"))
    assert countries_res.status_code == 200
    countries = countries_res.json()
    assert [c["country_code"] for c in countries] == ["CO", "US"]

    us_indicators = client.get(reverse("economy-indicators"), {"country_code": "US"}).json()
    assert len(us_indicators) == 1
    assert us_indicators[0]["code"] == "CPIAUCSL"
    assert us_indicators[0]["latest_value"] == "2.850000"
    assert us_indicators[0]["latest_period_date"] == "2026-02-01"
    assert us_indicators[0]["latest_publication_date"] == "2026-03-12"
    assert us_indicators[0]["source_name"] == "FRED"

    # Invalid frequency filter -> 400
    assert client.get(reverse("economy-indicators"), {"frequency": "HOURLY"}).status_code == 400

    # History endpoint + date filtering + 400/404 handling
    hist_url = reverse("economy-indicator-history", kwargs={"pk": cpi_us.id})
    hist_res = client.get(hist_url)
    assert hist_res.status_code == 200
    assert len(hist_res.json()["observations"]) == 2

    filtered = client.get(hist_url, {"start_date": "2026-02-01"})
    assert filtered.status_code == 200
    assert len(filtered.json()["observations"]) == 1

    assert client.get(hist_url, {"start_date": "bad-date"}).status_code == 400
    assert (
        client.get(reverse("economy-indicator-history", kwargs={"pk": uuid4()})).status_code == 404
    )

    # Failed ingestion records FAILED job
    with patch("integrations.economic_providers.fred.requests.get") as mock_get:
        mock_get.return_value = _mock_response(429, {})
        with pytest.raises(ProviderRateLimitError):
            ingest_economic_indicator(indicator=cpi_us, adapter=FREDProvider(api_key="k"))
    assert DataIngestionJob.objects.filter(
        provider=fred_provider, status=DataIngestionJob.Status.FAILED
    ).exists()


@pytest.mark.django_db
def test_openapi_schema_includes_economy_endpoints() -> None:
    client = APIClient()
    res = client.get(reverse("schema"), {"format": "json"})
    assert res.status_code == 200
    paths = res.json()["paths"]
    for path in [
        "/api/v1/economy/countries/",
        "/api/v1/economy/indicators/",
        "/api/v1/economy/indicators/{id}/history/",
    ]:
        assert path in paths, f"Missing OpenAPI path: {path}"
