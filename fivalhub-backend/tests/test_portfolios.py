from datetime import timedelta
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts import services as account_services
from apps.audit.models import AuditLog
from apps.data_engine.models import DataProvider
from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import FXRate, HistoricalPrice, Quote
from apps.portfolios import services as portfolio_services
from apps.portfolios.models import Portfolio, PortfolioAsset


def _login_user(email: str, enforce_csrf: bool = False) -> APIClient:
    _user, token = account_services.register_user(
        email=email,
        password="S3cure!Password",
        first_name="Ana",
        last_name="Investor",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    account_services.verify_user_email(token)
    api_client = APIClient(enforce_csrf_checks=enforce_csrf)
    res = api_client.post(
        reverse("auth-login"),
        {"email": email, "password": "S3cure!Password"},
        format="json",
    )
    assert res.status_code == 200
    return api_client


def _seed_market_fixtures():
    provider = DataProvider.objects.create(
        name="TestFeed",
        code="testfeed",
        category=DataProvider.Category.MARKET,
        base_url="https://testfeed.example.com",
    )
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
    sp500 = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.INDEX,
        name="S&P 500",
        slug="sp-500",
        country_code="US",
        currency="USD",
    )
    InstrumentIdentifier.objects.create(
        instrument=sp500,
        identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
        identifier_value="SPX",
    )
    return provider, aapl, sap, btc, sp500


@pytest.mark.django_db
def test_portfolios_require_authentication() -> None:
    anon = APIClient()
    assert anon.get(reverse("portfolio-list")).status_code == 401
    assert (
        anon.post(
            reverse("portfolio-list"),
            {"name": "Anon", "portfolio_type": "VIRTUAL"},
            format="json",
        ).status_code
        == 401
    )


@pytest.mark.django_db
def test_virtual_and_personal_portfolios_strict_separation_and_soft_delete() -> None:
    client = _login_user("sep@example.com")
    _provider, _aapl, _sap, _btc, sp500 = _seed_market_fixtures()

    v_res = client.post(
        reverse("portfolio-list"),
        {
            "name": "Simulacion Tech",
            "portfolio_type": "VIRTUAL",
            "base_currency": "USD",
            "initial_cash": "10000.00",
            "benchmark_instrument_slug": sp500.slug,
        },
        format="json",
    )
    assert v_res.status_code == 201
    v_id = v_res.json()["id"]
    assert v_res.json()["benchmark_instrument_slug"] == "sp-500"
    assert AuditLog.objects.filter(action="PORTFOLIO_CREATED").exists()

    p_res = client.post(
        reverse("portfolio-list"),
        {
            "name": "Patrimonio Real",
            "portfolio_type": "PERSONAL",
            "base_currency": "USD",
            "initial_cash": "5000.00",
        },
        format="json",
    )
    assert p_res.status_code == 201

    virtuals = client.get(reverse("portfolio-list"), {"portfolio_type": "VIRTUAL"}).json()
    personals = client.get(reverse("portfolio-list"), {"portfolio_type": "PERSONAL"}).json()
    assert len(virtuals) == 1 and virtuals[0]["portfolio_type"] == "VIRTUAL"
    assert len(personals) == 1 and personals[0]["portfolio_type"] == "PERSONAL"

    assert client.get(reverse("portfolio-list"), {"portfolio_type": "INVALID"}).status_code == 400

    # PATCH name
    patch_res = client.patch(
        reverse("portfolio-detail", kwargs={"pk": v_id}),
        {"name": "Simulacion Core"},
        format="json",
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["name"] == "Simulacion Core"

    # Soft delete
    del_res = client.delete(reverse("portfolio-detail", kwargs={"pk": v_id}))
    assert del_res.status_code == 204
    assert Portfolio.objects.get(id=v_id).is_active is False
    assert AuditLog.objects.filter(action="PORTFOLIO_DELETED").exists()
    assert client.get(reverse("portfolio-detail", kwargs={"pk": v_id})).status_code == 404


@pytest.mark.django_db
def test_transactions_buy_sell_partial_full_fractional_split_and_rebuild() -> None:
    client = _login_user("accounting@example.com")
    provider, aapl, _sap, btc, _sp500 = _seed_market_fixtures()
    now = timezone.now()

    port = client.post(
        reverse("portfolio-list"),
        {
            "name": "Core Accounting",
            "portfolio_type": "VIRTUAL",
            "base_currency": "USD",
            "initial_cash": "10000.00",
        },
        format="json",
    ).json()
    pid = port["id"]
    tx_url = reverse("portfolio-transactions", kwargs={"pk": pid})

    # BUY 10 AAPL @ 100 + 10 commission -> invested 1010, avg 101.00
    r1 = client.post(
        tx_url,
        {
            "transaction_type": "BUY",
            "instrument_slug": aapl.slug,
            "quantity": "10",
            "unit_price": "100",
            "commission": "10.00",
            "transaction_date": (now - timedelta(days=5)).isoformat(),
        },
        format="json",
    )
    assert r1.status_code == 201

    # Attempt to SELL 15 AAPL (exceeds 10) -> 400 INSUFFICIENT_POSITION
    bad_sell = client.post(
        tx_url,
        {
            "transaction_type": "SELL",
            "instrument_slug": aapl.slug,
            "quantity": "15",
            "unit_price": "120",
            "transaction_date": (now - timedelta(days=4)).isoformat(),
        },
        format="json",
    )
    assert bad_sell.status_code == 400
    assert bad_sell.json()["error"]["code"] == "INSUFFICIENT_POSITION"

    # Partial SELL 4 AAPL @ 121 - 4 commission => proceeds 480, cost basis 4*101=404 -> realized +76.00
    r2 = client.post(
        tx_url,
        {
            "transaction_type": "SELL",
            "instrument_slug": aapl.slug,
            "quantity": "4",
            "unit_price": "121",
            "commission": "4.00",
            "transaction_date": (now - timedelta(days=3)).isoformat(),
        },
        format="json",
    )
    assert r2.status_code == 201

    # DIVIDEND on AAPL: $24.00 -> realized_pnl becomes 76 + 24 = 100.00
    r3 = client.post(
        tx_url,
        {
            "transaction_type": "DIVIDEND",
            "instrument_slug": aapl.slug,
            "quantity": "0",
            "unit_price": "24.00",
            "transaction_date": (now - timedelta(days=2)).isoformat(),
        },
        format="json",
    )
    assert r3.status_code == 201

    # 2-for-1 SPLIT on remaining 6 AAPL -> 12 AAPL @ avg_cost 50.50
    r4 = client.post(
        tx_url,
        {
            "transaction_type": "SPLIT_ADJUSTMENT",
            "instrument_slug": aapl.slug,
            "quantity": "2",
            "unit_price": "0",
            "transaction_date": (now - timedelta(days=1)).isoformat(),
        },
        format="json",
    )
    assert r4.status_code == 201

    # Fractional crypto BUY: 0.00000001 BTC @ 100,000
    r5 = client.post(
        tx_url,
        {
            "transaction_type": "BUY",
            "instrument_slug": btc.slug,
            "quantity": "0.00000001",
            "unit_price": "100000",
            "transaction_date": now.isoformat(),
        },
        format="json",
    )
    assert r5.status_code == 201

    # Snapshot incremental PortfolioAsset state before rebuild
    portfolio_obj = Portfolio.objects.get(id=pid)
    before = {
        a.instrument_id: (a.quantity, a.average_cost, a.invested_amount, a.realized_pnl)
        for a in PortfolioAsset.objects.filter(portfolio=portfolio_obj)
    }
    assert before[aapl.id] == (
        Decimal("12.00000000"),
        Decimal("50.50000000"),
        Decimal("606.00"),
        Decimal("100.00"),
    )
    assert before[btc.id][0] == Decimal("0.00000001")

    # Rebuild from scratch and assert 100% identity with incremental projection
    portfolio_services.rebuild_portfolio_assets(portfolio=portfolio_obj)
    after = {
        a.instrument_id: (a.quantity, a.average_cost, a.invested_amount, a.realized_pnl)
        for a in PortfolioAsset.objects.filter(portfolio=portfolio_obj)
    }
    assert after == before

    # Full SELL of remaining 12 AAPL @ 60 -> proceeds 720, cost 606 -> realized +114 => total realized 214.00
    full_sell = client.post(
        tx_url,
        {
            "transaction_type": "SELL",
            "instrument_slug": aapl.slug,
            "quantity": "12",
            "unit_price": "60",
            "transaction_date": (now + timedelta(seconds=10)).isoformat(),
        },
        format="json",
    )
    assert full_sell.status_code == 201
    aapl_asset = PortfolioAsset.objects.get(portfolio=portfolio_obj, instrument=aapl)
    assert aapl_asset.quantity == Decimal("0.00000000")
    assert aapl_asset.invested_amount == Decimal("0.00")
    assert aapl_asset.realized_pnl == Decimal("214.00")

    # Add quote for BTC so positions endpoint values it
    Quote.objects.create(
        instrument=btc,
        provider=provider,
        price=Decimal("100000.00"),
        currency="USD",
        market_timestamp=now,
    )
    pos_res = client.get(reverse("portfolio-positions", kwargs={"pk": pid}))
    assert pos_res.status_code == 200
    assert len(pos_res.json()) == 2


@pytest.mark.django_db
def test_multicurrency_reconciliation_with_fx_rate_benchmark_and_allocation() -> None:
    client = _login_user("fx@example.com")
    provider, _aapl, sap, _btc, sp500 = _seed_market_fixtures()
    t0 = timezone.now() - timedelta(days=2)
    t1 = timezone.now() - timedelta(days=1)

    port = client.post(
        reverse("portfolio-list"),
        {
            "name": "Global USD",
            "portfolio_type": "PERSONAL",
            "base_currency": "USD",
            "initial_cash": "5000.00",
            "benchmark_instrument_slug": sp500.slug,
        },
        format="json",
    ).json()
    pid = port["id"]
    tx_url = reverse("portfolio-transactions", kwargs={"pk": pid})

    # Without FXRate for EUR/USD, registering EUR tx without manual FX fails with MISSING_FX_RATE
    missing_fx = client.post(
        tx_url,
        {
            "transaction_type": "BUY",
            "instrument_slug": sap.slug,
            "quantity": "10",
            "unit_price": "100.00",
            "currency": "EUR",
            "transaction_date": t0.isoformat(),
        },
        format="json",
    )
    assert missing_fx.status_code == 400
    assert missing_fx.json()["error"]["code"] == "MISSING_FX_RATE"

    # Seed historical EUR/USD FXRate: 1.10 at t0, 1.20 at t1
    FXRate.objects.create(
        base_currency="EUR",
        quote_currency="USD",
        rate=Decimal("1.10000000"),
        timestamp=t0,
        provider=provider,
    )
    FXRate.objects.create(
        base_currency="EUR",
        quote_currency="USD",
        rate=Decimal("1.20000000"),
        timestamp=t1,
        provider=provider,
    )

    # BUY 10 SAP @ 100 EUR at t0 (FX 1.10 -> invested = 1100.00 USD)
    buy_res = client.post(
        tx_url,
        {
            "transaction_type": "BUY",
            "instrument_slug": sap.slug,
            "quantity": "10",
            "unit_price": "100.00",
            "currency": "EUR",
            "transaction_date": t0.isoformat(),
        },
        format="json",
    )
    assert buy_res.status_code == 201
    assert buy_res.json()["exchange_rate_to_base"] == "1.10000000"

    # Current quote for SAP: 110 EUR @ latest FX 1.20 => 132.00 USD/share -> market_value 1320.00 USD
    # Unrealized PnL = 1320.00 - 1100.00 = +220.00 USD (+20.0000%)
    Quote.objects.create(
        instrument=sap,
        provider=provider,
        price=Decimal("110.00"),
        currency="EUR",
        market_timestamp=t1,
    )
    HistoricalPrice.objects.create(
        instrument=sap, provider=provider, interval="1d",
        open=Decimal("100"), high=Decimal("105"), low=Decimal("99"), close=Decimal("100"),
        timestamp=t0,
    )
    HistoricalPrice.objects.create(
        instrument=sap, provider=provider, interval="1d",
        open=Decimal("105"), high=Decimal("112"), low=Decimal("104"), close=Decimal("110"),
        timestamp=t1,
    )
    HistoricalPrice.objects.create(
        instrument=sp500, provider=provider, interval="1d",
        open=Decimal("5000"), high=Decimal("5010"), low=Decimal("4990"), close=Decimal("5000"),
        timestamp=t0,
    )
    HistoricalPrice.objects.create(
        instrument=sp500, provider=provider, interval="1d",
        open=Decimal("5010"), high=Decimal("5260"), low=Decimal("5000"), close=Decimal("5250"),
        timestamp=t1,
    )

    positions = client.get(reverse("portfolio-positions", kwargs={"pk": pid})).json()
    assert len(positions) == 1
    assert positions[0]["invested_amount"] == "1100.00"
    assert positions[0]["fx_rate_to_base"] == "1.20000000"
    assert positions[0]["market_value"] == "1320.00"
    assert positions[0]["unrealized_pnl"] == "220.00"
    assert positions[0]["unrealized_pnl_percent"] == "20.0000"

    perf = client.get(reverse("portfolio-performance", kwargs={"pk": pid})).json()
    assert perf["cash_balance"] == "3900.00"
    assert perf["holdings_market_value"] == "1320.00"
    assert perf["total_value"] == "5220.00"
    assert perf["unrealized_pnl"] == "220.00"
    assert perf["benchmark_slug"] == "sp-500"
    assert len(perf["series"]) == 2
    assert perf["series"][-1]["benchmark_return_percent"] == "5.0000"

    alloc = client.get(reverse("portfolio-allocation", kwargs={"pk": pid})).json()
    assert alloc["total_value"] == "5220.00"
    asset_weights = sum(Decimal(s["weight_percent"]) for s in alloc["by_asset"])
    assert abs(asset_weights - Decimal("100")) <= Decimal("0.01")
    currencies = {s["key"] for s in alloc["by_currency"]}
    assert currencies == {"USD", "EUR"}


@pytest.mark.django_db
def test_portfolios_anti_idor_and_csrf_enforcement() -> None:
    client_a = _login_user("port-a@example.com")
    client_b = _login_user("port-b@example.com")

    created = client_a.post(
        reverse("portfolio-list"),
        {"name": "Private A", "portfolio_type": "PERSONAL", "initial_cash": "1000.00"},
        format="json",
    ).json()
    pid = created["id"]

    # User B cannot access ANY endpoint for User A's portfolio
    assert client_b.get(reverse("portfolio-list")).json() == []
    assert client_b.get(reverse("portfolio-detail", kwargs={"pk": pid})).status_code == 404
    assert (
        client_b.patch(
            reverse("portfolio-detail", kwargs={"pk": pid}), {"name": "Hacked"}, format="json"
        ).status_code
        == 404
    )
    assert client_b.delete(reverse("portfolio-detail", kwargs={"pk": pid})).status_code == 404
    assert client_b.get(reverse("portfolio-transactions", kwargs={"pk": pid})).status_code == 404
    assert (
        client_b.post(
            reverse("portfolio-transactions", kwargs={"pk": pid}),
            {"transaction_type": "DEPOSIT", "unit_price": "500.00"},
            format="json",
        ).status_code
        == 404
    )
    assert client_b.get(reverse("portfolio-positions", kwargs={"pk": pid})).status_code == 404
    assert client_b.get(reverse("portfolio-performance", kwargs={"pk": pid})).status_code == 404
    assert client_b.get(reverse("portfolio-allocation", kwargs={"pk": pid})).status_code == 404

    # CSRF check with cookie auth
    csrf_client = _login_user("port-csrf@example.com", enforce_csrf=True)
    blocked = csrf_client.post(
        reverse("portfolio-list"),
        {"name": "Blocked", "portfolio_type": "VIRTUAL"},
        format="json",
    )
    assert blocked.status_code == 403

    token = csrf_client.cookies["csrftoken"].value
    allowed = csrf_client.post(
        reverse("portfolio-list"),
        {"name": "Allowed", "portfolio_type": "VIRTUAL"},
        format="json",
        HTTP_X_CSRFTOKEN=token,
    )
    assert allowed.status_code == 201


@pytest.mark.django_db
def test_openapi_schema_includes_portfolio_endpoints() -> None:
    client = APIClient()
    res = client.get(reverse("schema"), {"format": "json"})
    assert res.status_code == 200
    paths = res.json()["paths"]
    for path in [
        "/api/v1/portfolios/",
        "/api/v1/portfolios/{id}/",
        "/api/v1/portfolios/{id}/transactions/",
        "/api/v1/portfolios/{id}/positions/",
        "/api/v1/portfolios/{id}/performance/",
        "/api/v1/portfolios/{id}/allocation/",
    ]:
        assert path in paths, f"Missing OpenAPI path: {path}"
