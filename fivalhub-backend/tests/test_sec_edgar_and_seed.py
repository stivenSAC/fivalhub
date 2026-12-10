from decimal import Decimal

import httpx
import pytest
from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APIClient

from apps.instruments.models import Instrument
from integrations.market_providers.sec_edgar import SECEdgarProvider


def _mock_client(status_code: int, json_body: dict) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        assert "User-Agent" in request.headers
        return httpx.Response(status_code, json=json_body)

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_sec_edgar_adapter_extracts_us_gaap_decimal_facts() -> None:
    payload = {
        "entityName": "Apple Inc.",
        "facts": {
            "us-gaap": {
                "Revenues": {
                    "units": {
                        "USD": [
                            {"val": 383285000000, "end": "2023-09-30", "filed": "2023-11-03", "form": "10-K"},
                            {"val": 391035000000, "end": "2024-09-28", "filed": "2024-11-01", "form": "10-K"},
                        ]
                    }
                },
                "NetIncomeLoss": {
                    "units": {
                        "USD": [
                            {"val": 93736000000, "end": "2024-09-28", "filed": "2024-11-01", "form": "10-K"},
                        ]
                    }
                },
                "EarningsPerShareDiluted": {
                    "units": {
                        "USD/shares": [
                            {"val": 6.08, "end": "2024-09-28", "filed": "2024-11-01", "form": "10-K"},
                        ]
                    }
                },
            }
        },
    }
    adapter = SECEdgarProvider(
        user_agent="FivalHubTest/0.1 (qa@fivalhub.com)",
        client=_mock_client(200, payload),
    )

    facts = adapter.fetch_fundamentals("320193")
    assert facts.cik == "0000320193"
    assert facts.entity_name == "Apple Inc."
    assert facts.revenue == Decimal("391035000000")
    assert facts.net_income == Decimal("93736000000")
    assert facts.eps_diluted == Decimal("6.08")
    assert facts.form_type == "10-K"


@pytest.mark.django_db
def test_seed_initial_data_is_idempotent_and_fundamentals_endpoint_works() -> None:
    call_command("seed_initial_data")
    first_count = Instrument.objects.count()
    call_command("seed_initial_data")
    assert Instrument.objects.count() == first_count
    assert first_count == 30

    client = APIClient()

    # Forex USD/COP is searchable and has 1Y (365d) + 1D (24h) historical candles
    fx_search = client.get(reverse("instruments-list"), {"search": "colombiano"})
    assert fx_search.status_code == 200
    assert any(item["slug"] == "usd-cop" for item in fx_search.json()["results"])

    fx_hist_1y = client.get(
        reverse("instruments-history", kwargs={"id_or_slug": "usd-cop"}),
        {"interval": "1d", "range": "1Y"},
    )
    assert fx_hist_1y.status_code == 200
    assert len(fx_hist_1y.json()) >= 360

    btc_hist_1d = client.get(
        reverse("instruments-history", kwargs={"id_or_slug": "bitcoin"}),
        {"interval": "1h", "range": "1D"},
    )
    assert btc_hist_1d.status_code == 200
    assert len(btc_hist_1d.json()) >= 20

    # Stock has applicable fundamentals
    aapl_res = client.get(reverse("instruments-fundamentals", kwargs={"id_or_slug": "apple-inc"}))
    assert aapl_res.status_code == 200
    body = aapl_res.json()
    assert body["applicable"] is True
    assert body["source"] == "SEC EDGAR"
    assert body["metrics"]["eps_diluted"] == "6.08"

    # Crypto returns applicable=False and empty metrics (never invented numbers)
    btc_res = client.get(reverse("instruments-fundamentals", kwargs={"id_or_slug": "bitcoin"}))
    assert btc_res.status_code == 200
    assert btc_res.json()["applicable"] is False
    assert btc_res.json()["metrics"] == {}
