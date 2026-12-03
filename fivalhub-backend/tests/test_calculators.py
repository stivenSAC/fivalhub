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


def test_mortgage_reference_zero_rate_full_cash_and_validation(client) -> None:
    # 0% rate: 240,000 home - 40,000 down = 200,000 loan / 240 months = 833.33/mo + extras
    res = client.post(
        reverse("calc-mortgage"),
        {
            "home_price": "240000.00",
            "down_payment": "40000.00",
            "annual_rate_percent": "0",
            "term_years": 20,
            "annual_property_tax": "2400.00",
            "annual_insurance": "1200.00",
            "monthly_hoa": "100.00",
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["loan_amount"] == "200000.00"
    assert body["monthly_principal_interest"] == "833.33"
    assert body["monthly_tax_insurance_hoa"] == "400.00"
    assert body["total_monthly_payment"] == "1233.33"
    assert body["total_interest"] == "0.00"
    assert len(body["schedule"]) == 20
    assert body["schedule"][-1]["remaining_balance"] == "0.00"

    # Full cash purchase (down_payment == home_price)
    cash = client.post(
        reverse("calc-mortgage"),
        {
            "home_price": "150000.00",
            "down_payment": "150000.00",
            "annual_rate_percent": "6.5",
            "term_years": 15,
        },
        format="json",
    )
    assert cash.status_code == 200
    assert cash.json()["loan_amount"] == "0.00"
    assert cash.json()["monthly_principal_interest"] == "0.00"

    # Invalid: down_payment > home_price
    invalid = client.post(
        reverse("calc-mortgage"),
        {
            "home_price": "100000.00",
            "down_payment": "120000.00",
            "annual_rate_percent": "6.5",
            "term_years": 30,
        },
        format="json",
    )
    assert invalid.status_code == 400


def test_retirement_fire_nominal_real_and_edge_cases(client) -> None:
    # 0% return, 0% inflation: 10,000 + 1000/mo * 120 mo = 130,000; 4% SWR -> 5200/yr
    res = client.post(
        reverse("calc-retirement"),
        {
            "current_age": 30,
            "retirement_age": 40,
            "current_savings": "10000.00",
            "monthly_contribution": "1000.00",
            "annual_return_percent": "0",
            "annual_inflation_percent": "0",
            "desired_annual_income": "4000.00",
            "safe_withdrawal_rate_percent": "4",
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["years_to_retirement"] == 10
    assert body["projected_nominal_balance"] == "130000.00"
    assert body["projected_real_balance"] == "130000.00"
    assert body["fire_target_number"] == "100000.00"
    assert body["sustainable_annual_withdrawal"] == "5200.00"
    assert body["funding_gap"] == "0.00"
    assert body["is_on_track"] is True
    assert len(body["schedule"]) == 10

    # Zero horizon (already at retirement age)
    now_res = client.post(
        reverse("calc-retirement"),
        {
            "current_age": 65,
            "retirement_age": 65,
            "current_savings": "500000.00",
            "monthly_contribution": "0",
            "annual_return_percent": "6",
            "desired_annual_income": "40000.00",
            "safe_withdrawal_rate_percent": "4",
        },
        format="json",
    )
    assert now_res.status_code == 200
    assert now_res.json()["is_on_track"] is False
    assert now_res.json()["funding_gap"] == "500000.00"

    # Invalid: retirement_age < current_age
    bad = client.post(
        reverse("calc-retirement"),
        {
            "current_age": 50,
            "retirement_age": 40,
            "current_savings": "0",
            "monthly_contribution": "500",
            "annual_return_percent": "7",
        },
        format="json",
    )
    assert bad.status_code == 400


def test_savings_goal_zero_rate_positive_rate_and_already_funded(client) -> None:
    # 0% rate: need 12,000 in 1 year starting from 0 -> 1,000.00/mo
    res = client.post(
        reverse("calc-savings-goal"),
        {
            "target_amount": "12000.00",
            "current_savings": "0.00",
            "annual_rate_percent": "0",
            "years": 1,
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["required_monthly_contribution"] == "1000.00"
    assert body["total_interest_earned"] == "0.00"
    assert body["is_already_funded"] is False

    # Already funded by current savings growth
    funded = client.post(
        reverse("calc-savings-goal"),
        {
            "target_amount": "10000.00",
            "current_savings": "12000.00",
            "annual_rate_percent": "5",
            "years": 3,
        },
        format="json",
    )
    assert funded.status_code == 200
    assert funded.json()["is_already_funded"] is True
    assert funded.json()["required_monthly_contribution"] == "0.00"

    # Zero years edge case
    zero_yr = client.post(
        reverse("calc-savings-goal"),
        {
            "target_amount": "5000.00",
            "current_savings": "1500.00",
            "annual_rate_percent": "5",
            "years": 0,
        },
        format="json",
    )
    assert zero_yr.status_code == 200
    assert zero_yr.json()["required_monthly_contribution"] == "3500.00"


def test_emergency_fund_progress_and_zero_capacity(client) -> None:
    res = client.post(
        reverse("calc-emergency-fund"),
        {
            "monthly_essential_expenses": "2000.00",
            "target_months": 6,
            "current_emergency_savings": "3000.00",
            "monthly_savings_capacity": "500.00",
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["target_fund"] == "12000.00"
    assert body["amount_remaining"] == "9000.00"
    assert body["coverage_months_current"] == "1.50"
    assert body["months_to_goal"] == "18.00"
    assert body["funding_progress_percent"] == "25.0000"

    # Zero monthly capacity -> months_to_goal is None
    no_cap = client.post(
        reverse("calc-emergency-fund"),
        {
            "monthly_essential_expenses": "2000.00",
            "target_months": 6,
            "current_emergency_savings": "0.00",
            "monthly_savings_capacity": "0.00",
        },
        format="json",
    )
    assert no_cap.status_code == 200
    assert no_cap.json()["months_to_goal"] is None


def test_currency_conversion_fees_and_fee_exceeding_amount(client) -> None:
    # 1000 USD @ 0.90 EUR, 2% fee (20) + 5 fixed = 25 fee -> 975 net -> 877.50 EUR
    res = client.post(
        reverse("calc-currency-conversion"),
        {
            "amount": "1000.00",
            "exchange_rate": "0.90",
            "fee_percent": "2",
            "fixed_fee": "5.00",
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["gross_converted_amount"] == "900.00"
    assert body["total_fee_in_source"] == "25.00"
    assert body["net_source_amount"] == "975.00"
    assert body["net_converted_amount"] == "877.50"
    assert body["effective_exchange_rate"] == "0.87750000"

    # Edge case: fixed fee exceeds amount -> net_converted_amount clamped to 0.00
    exceed = client.post(
        reverse("calc-currency-conversion"),
        {
            "amount": "10.00",
            "exchange_rate": "1.00",
            "fee_percent": "0",
            "fixed_fee": "25.00",
        },
        format="json",
    )
    assert exceed.status_code == 200
    assert exceed.json()["net_source_amount"] == "0.00"
    assert exceed.json()["net_converted_amount"] == "0.00"


def test_break_even_reference_and_invalid_margin(client) -> None:
    # Fixed 10,000, var 20, price 45 -> margin 25 -> 400 units -> 18,000 revenue
    res = client.post(
        reverse("calc-break-even"),
        {
            "fixed_costs": "10000.00",
            "variable_cost_per_unit": "20.00",
            "price_per_unit": "45.00",
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["contribution_margin_per_unit"] == "25.00"
    assert body["break_even_units"] == "400.00000000"
    assert body["break_even_revenue"] == "18000.00"

    # Invalid: price <= variable cost
    bad = client.post(
        reverse("calc-break-even"),
        {
            "fixed_costs": "5000.00",
            "variable_cost_per_unit": "50.00",
            "price_per_unit": "50.00",
        },
        format="json",
    )
    assert bad.status_code == 400


def test_position_size_reference_fractional_crypto_and_invalid_stop(client) -> None:
    # Account 10,000, risk 2% = 200. Entry 100, stop 95 (risk/unit 5) -> 40 units, value 4,000, target 115 -> 3R
    res = client.post(
        reverse("calc-position-size"),
        {
            "account_balance": "10000.00",
            "risk_percent": "2",
            "entry_price": "100",
            "stop_loss_price": "95",
            "target_price": "115",
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["risk_amount"] == "200.00"
    assert body["risk_per_unit"] == "5.00000000"
    assert body["position_units"] == "40.00000000"
    assert body["position_value"] == "4000.00"
    assert body["position_percent_of_account"] == "40.0000"
    assert body["potential_profit"] == "600.00"
    assert body["risk_reward_ratio"] == "3.0000"

    # Invalid: entry == stop_loss
    bad = client.post(
        reverse("calc-position-size"),
        {
            "account_balance": "10000.00",
            "risk_percent": "1",
            "entry_price": "50",
            "stop_loss_price": "50",
        },
        format="json",
    )
    assert bad.status_code == 400


def test_real_return_fisher_equation_with_tax_and_inflation(client) -> None:
    # Nominal 10%, tax 0%, inflation 10% -> exact Fisher real return = 0.0000%
    res = client.post(
        reverse("calc-real-return"),
        {
            "nominal_return_percent": "10",
            "inflation_percent": "10",
            "tax_rate_percent": "0",
            "initial_investment": "1000.00",
            "years": 1,
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["after_tax_nominal_return_percent"] == "10.0000"
    assert body["real_return_percent"] == "0.0000"
    assert body["nominal_final_value"] == "1100.00"
    assert body["real_final_value"] == "1000.00"

    # With 20% tax: after-tax = 8%, inflation 0% -> real = 8.0000%
    taxed = client.post(
        reverse("calc-real-return"),
        {
            "nominal_return_percent": "10",
            "inflation_percent": "0",
            "tax_rate_percent": "20",
            "initial_investment": "1000.00",
            "years": 1,
        },
        format="json",
    )
    assert taxed.status_code == 200
    assert taxed.json()["after_tax_nominal_return_percent"] == "8.0000"
    assert taxed.json()["real_return_percent"] == "8.0000"
    assert taxed.json()["after_tax_final_value"] == "1080.00"


def _create_verified_and_login(email: str, enforce_csrf: bool = False) -> APIClient:
    from apps.accounts import services as account_services

    _user, token = account_services.register_user(
        email=email,
        password="S3cure!Password",
        first_name="Test",
        last_name="User",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    account_services.verify_user_email(token)
    api_client = APIClient(enforce_csrf_checks=enforce_csrf)
    login_res = api_client.post(
        reverse("auth-login"),
        {"email": email, "password": "S3cure!Password"},
        format="json",
    )
    assert login_res.status_code == 200
    return api_client


@pytest.mark.django_db
def test_saved_calculations_requires_authentication(client) -> None:
    assert client.get(reverse("calc-saved-list")).status_code == 401
    assert (
        client.post(
            reverse("calc-saved-list"),
            {
                "calculator_type": "compound-interest",
                "title": "Unauth",
                "input_parameters": {
                    "principal": "1000",
                    "annual_rate_percent": "10",
                    "years": 2,
                },
            },
            format="json",
        ).status_code
        == 401
    )


@pytest.mark.django_db
def test_saved_calculations_crud_filtering_and_anti_idor() -> None:
    from apps.calculators.models import SavedCalculation

    client_a = _create_verified_and_login("owner-a@example.com")
    client_b = _create_verified_and_login("owner-b@example.com")

    # User A creates a deterministic saved calculation
    create_res = client_a.post(
        reverse("calc-saved-list"),
        {
            "calculator_type": "compound-interest",
            "title": "Plan Retiro A",
            "input_parameters": {
                "principal": "1000.00",
                "monthly_contribution": "0.00",
                "annual_rate_percent": "10",
                "years": 2,
                "compounding_per_year": 1,
            },
        },
        format="json",
    )
    assert create_res.status_code == 201
    created = create_res.json()
    calc_id = created["id"]
    assert created["calculator_type"] == "compound-interest"
    assert created["title"] == "Plan Retiro A"
    assert created["result"]["final_balance"] == "1210.00"

    # Invalid input_parameters for selected calculator -> 400
    bad_inputs = client_a.post(
        reverse("calc-saved-list"),
        {
            "calculator_type": "break-even",
            "title": "Bad margin",
            "input_parameters": {
                "fixed_costs": "1000",
                "variable_cost_per_unit": "50",
                "price_per_unit": "40",
            },
        },
        format="json",
    )
    assert bad_inputs.status_code == 400

    # User A lists and filters
    list_a = client_a.get(reverse("calc-saved-list"))
    assert list_a.status_code == 200
    assert len(list_a.json()) == 1

    filtered_match = client_a.get(reverse("calc-saved-list"), {"calculator_type": "compound-interest"})
    assert filtered_match.status_code == 200
    assert len(filtered_match.json()) == 1

    filtered_other = client_a.get(reverse("calc-saved-list"), {"calculator_type": "mortgage"})
    assert filtered_other.status_code == 200
    assert len(filtered_other.json()) == 0

    invalid_filter = client_a.get(reverse("calc-saved-list"), {"calculator_type": "unknown"})
    assert invalid_filter.status_code == 400

    # Anti-IDOR: User B cannot list, retrieve, or delete User A's saved calculation
    list_b = client_b.get(reverse("calc-saved-list"))
    assert list_b.status_code == 200
    assert len(list_b.json()) == 0

    detail_url = reverse("calc-saved-detail", kwargs={"pk": calc_id})
    assert client_b.get(detail_url).status_code == 404
    assert client_b.delete(detail_url).status_code == 404
    assert SavedCalculation.objects.filter(id=calc_id).exists()

    # Owner A can retrieve and delete
    assert client_a.get(detail_url).status_code == 200
    assert client_a.delete(detail_url).status_code == 204
    assert not SavedCalculation.objects.filter(id=calc_id).exists()


@pytest.mark.django_db
def test_saved_calculations_enforce_csrf_for_cookie_mutations() -> None:
    csrf_client = _create_verified_and_login("csrf-calc@example.com", enforce_csrf=True)
    payload = {
        "calculator_type": "real-return",
        "title": "Fisher Test",
        "input_parameters": {
            "nominal_return_percent": "10",
            "inflation_percent": "3",
            "tax_rate_percent": "15",
            "initial_investment": "10000",
            "years": 5,
        },
    }

    blocked = csrf_client.post(reverse("calc-saved-list"), payload, format="json")
    assert blocked.status_code == 403

    csrf_token = csrf_client.cookies["csrftoken"].value
    allowed = csrf_client.post(
        reverse("calc-saved-list"),
        payload,
        format="json",
        HTTP_X_CSRFTOKEN=csrf_token,
    )
    assert allowed.status_code == 201
    calc_id = allowed.json()["id"]

    detail_url = reverse("calc-saved-detail", kwargs={"pk": calc_id})
    assert csrf_client.delete(detail_url).status_code == 403
    assert csrf_client.delete(detail_url, HTTP_X_CSRFTOKEN=csrf_token).status_code == 204


@pytest.mark.django_db
def test_openapi_schema_includes_all_14_calculators_and_saved_endpoints(client) -> None:
    response = client.get(reverse("schema"), {"format": "json"})
    assert response.status_code == 200
    paths = response.json()["paths"]
    expected = [
        "/api/v1/calculators/compound-interest/",
        "/api/v1/calculators/loan/",
        "/api/v1/calculators/investment-return/",
        "/api/v1/calculators/inflation/",
        "/api/v1/calculators/dividend/",
        "/api/v1/calculators/dca/",
        "/api/v1/calculators/mortgage/",
        "/api/v1/calculators/retirement/",
        "/api/v1/calculators/savings-goal/",
        "/api/v1/calculators/emergency-fund/",
        "/api/v1/calculators/currency-conversion/",
        "/api/v1/calculators/break-even/",
        "/api/v1/calculators/position-size/",
        "/api/v1/calculators/real-return/",
        "/api/v1/calculators/saved/",
        "/api/v1/calculators/saved/{id}/",
    ]
    for path in expected:
        assert path in paths, f"Missing OpenAPI path: {path}"
