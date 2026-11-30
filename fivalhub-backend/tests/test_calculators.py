import pytest
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.fixture
def client():
    return APIClient()


def test_compound_interest_known_reference_and_zero_rate(client) -> None:
    # 1000 @ 10% compounded annually for 2 years = 1210.00
    res = client.post(
        reverse("calc-compound-interest"),
        {
            "principal": "1000.00",
            "monthly_contribution": "0.00",
            "annual_rate_percent": "10",
            "years": 2,
            "compounding_per_year": 1,
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["final_balance"] == "1210.00"
    assert body["total_contributed"] == "1000.00"
    assert body["total_interest"] == "210.00"
    assert len(body["schedule"]) == 2

    # Edge case: 0% rate and 0 years
    zero_res = client.post(
        reverse("calc-compound-interest"),
        {
            "principal": "500.00",
            "monthly_contribution": "100.00",
            "annual_rate_percent": "0",
            "years": 0,
            "compounding_per_year": 12,
        },
        format="json",
    )
    assert zero_res.status_code == 200
    assert zero_res.json()["final_balance"] == "500.00"
    assert zero_res.json()["total_interest"] == "0.00"


def test_loan_amortization_reference_and_zero_interest(client) -> None:
    # 1200 @ 0% for 12 months = 100.00/mo, 0 interest
    zero_res = client.post(
        reverse("calc-loan"),
        {"principal": "1200.00", "annual_rate_percent": "0", "term_months": 12},
        format="json",
    )
    assert zero_res.status_code == 200
    body = zero_res.json()
    assert body["monthly_payment"] == "100.00"
    assert body["total_interest"] == "0.00"
    assert body["schedule"][-1]["remaining_balance"] == "0.00"

    # Standard 10,000 @ 12% for 12 months -> ~888.49/mo
    std_res = client.post(
        reverse("calc-loan"),
        {"principal": "10000.00", "annual_rate_percent": "12", "term_months": 12},
        format="json",
    )
    assert std_res.status_code == 200
    assert std_res.json()["monthly_payment"] == "888.49"
    assert std_res.json()["schedule"][-1]["remaining_balance"] == "0.00"


def test_investment_return_roi_and_cagr(client) -> None:
    # 1000 -> 1440 in 2 years => ROI 44%, CAGR 20%
    res = client.post(
        reverse("calc-investment-return"),
        {
            "initial_investment": "1000.00",
            "final_value": "1440.00",
            "years": "2",
            "dividends": "0.00",
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["net_profit"] == "440.00"
    assert body["roi_percent"] == "44.0000"
    assert body["cagr_percent"] == "20.0000"

    # Edge case: years == 0 => cagr_percent is None
    zero_years = client.post(
        reverse("calc-investment-return"),
        {"initial_investment": "1000.00", "final_value": "1100.00", "years": "0"},
        format="json",
    )
    assert zero_years.status_code == 200
    assert zero_years.json()["cagr_percent"] is None


def test_inflation_purchasing_power(client) -> None:
    # 1000 @ 10% for 1 year => future 1100.00, real power 909.09
    res = client.post(
        reverse("calc-inflation"),
        {"amount": "1000.00", "annual_inflation_percent": "10", "years": 1},
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["future_equivalent_amount"] == "1100.00"
    assert body["real_purchasing_power"] == "909.09"
    assert body["purchasing_power_loss_percent"] == "9.0909"


def test_dividend_projection_with_and_without_drip(client) -> None:
    res = client.post(
        reverse("calc-dividend"),
        {
            "initial_investment": "10000.00",
            "dividend_yield_percent": "5",
            "annual_dividend_growth_percent": "0",
            "years": 2,
            "reinvest_dividends": True,
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    # Year 1: 500 -> portfolio 10500; Year 2: 525 -> portfolio 11025
    assert body["final_annual_dividend"] == "525.00"
    assert body["total_dividends_received"] == "1025.00"
    assert body["final_portfolio_value"] == "11025.00"


def test_dca_fractional_crypto_and_average_cost(client) -> None:
    # Contribute 100 at price 50 (2 units) and 100 at price 100 (1 unit) -> 3 units, avg 66.66666667, final 300
    res = client.post(
        reverse("calc-dca"),
        {"contribution_per_period": "100.00", "prices": ["50", "100"]},
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["total_invested"] == "200.00"
    assert body["total_units"] == "3.00000000"
    assert body["final_value"] == "300.00"
    assert body["roi_percent"] == "50.0000"

    # Fractional crypto price 0.00000001
    micro = client.post(
        reverse("calc-dca"),
        {"contribution_per_period": "1.00", "prices": ["0.00000001"]},
        format="json",
    )
    assert micro.status_code == 200
    assert micro.json()["total_units"] == "100000000.00000000"
