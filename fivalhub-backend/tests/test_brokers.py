from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.brokers.models import Broker


@pytest.mark.django_db
def test_brokers_directory_filters_detail_and_comparison() -> None:
    ibkr = Broker.objects.create(
        name="Interactive Brokers",
        slug="interactive-brokers",
        website="https://www.interactivebrokers.com",
        headquarters_country="US",
        supported_countries=["US", "CO", "MX", "ES"],
        regulators=["SEC", "FINRA", "FCA"],
        supported_assets=["STOCK", "ETF", "BOND", "FOREX"],
        base_currencies=["USD", "EUR"],
        min_deposit=Decimal("0.00"),
        min_deposit_currency="USD",
        stock_commission_text="$0.005/share",
        fx_fee_percent=Decimal("0.0020"),
        has_fractional_shares=True,
        has_demo_account=True,
    )
    xtb = Broker.objects.create(
        name="XTB",
        slug="xtb",
        website="https://www.xtb.com",
        headquarters_country="PL",
        supported_countries=["ES", "CO", "MX"],
        regulators=["KNF", "FCA", "CNMV"],
        supported_assets=["STOCK", "ETF", "FOREX"],
        base_currencies=["USD", "EUR"],
        min_deposit=Decimal("10.00"),
        min_deposit_currency="USD",
        stock_commission_text="0% up to 100k EUR/mo",
        fx_fee_percent=Decimal("0.5000"),
        has_fractional_shares=True,
        has_demo_account=True,
    )
    Broker.objects.create(
        name="Inactive Broker",
        slug="inactive-broker",
        website="https://inactive.example.com",
        headquarters_country="US",
        is_active=False,
    )

    client = APIClient()

    # Directory filters
    all_brokers = client.get(reverse("broker-list")).json()
    assert len(all_brokers) == 2

    us_brokers = client.get(reverse("broker-list"), {"country": "US"}).json()
    assert [b["slug"] for b in us_brokers] == ["interactive-brokers"]

    cnmv_brokers = client.get(reverse("broker-list"), {"regulator": "CNMV"}).json()
    assert [b["slug"] for b in cnmv_brokers] == ["xtb"]

    bond_brokers = client.get(reverse("broker-list"), {"asset_type": "BOND"}).json()
    assert [b["slug"] for b in bond_brokers] == ["interactive-brokers"]

    # Detail
    assert client.get(reverse("broker-detail", kwargs={"slug": "xtb"})).status_code == 200
    assert client.get(reverse("broker-detail", kwargs={"slug": "inactive-broker"})).status_code == 404

    # Comparison by slug + UUID with country_code="US"
    comp = client.post(
        reverse("compare-brokers"),
        {"brokers": [ibkr.slug, str(xtb.id)], "country_code": "US"},
        format="json",
    )
    assert comp.status_code == 200
    body = comp.json()
    assert body["lowest_min_deposit_slug"] == "interactive-brokers"
    assert body["lowest_fx_fee_slug"] == "interactive-brokers"
    assert body["common_regulators"] == ["FCA"]
    avail_by_slug = {b["slug"]: b["available_in_country"] for b in body["brokers"]}
    assert avail_by_slug == {"interactive-brokers": True, "xtb": False}

    # Edge cases: duplicate broker -> < 2 distinct -> 400; unknown broker -> 404
    dup = client.post(
        reverse("compare-brokers"),
        {"brokers": [ibkr.slug, ibkr.slug]},
        format="json",
    )
    assert dup.status_code == 400
    missing = client.post(
        reverse("compare-brokers"),
        {"brokers": [ibkr.slug, "does-not-exist"]},
        format="json",
    )
    assert missing.status_code == 404


@pytest.mark.django_db
def test_openapi_schema_includes_brokers_endpoints() -> None:
    client = APIClient()
    res = client.get(reverse("schema"), {"format": "json"})
    assert res.status_code == 200
    paths = res.json()["paths"]
    assert "/api/v1/brokers/" in paths
    assert "/api/v1/brokers/{slug}/" in paths
    assert "/api/v1/comparisons/brokers/" in paths
