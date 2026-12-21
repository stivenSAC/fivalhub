from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.calculators import services_extended as svc


def test_rule_of_72_and_cd_fixed_deposit_reference_values() -> None:
    r72 = svc.calculate_rule_of_72(annual_rate_percent=Decimal("8"), initial_amount=Decimal("10000"))
    assert r72["rule_of_72_years"] == Decimal("9.00")
    assert r72["exact_doubling_years"] == Decimal("9.01")
    assert r72["doubled_amount"] == Decimal("20000.00")

    cdt = svc.calculate_cd_fixed_deposit(
        principal=Decimal("10000000"),
        annual_effective_rate_percent=Decimal("10"),
        term_days=365,
        withholding_tax_percent=Decimal("4"),
    )
    assert cdt["gross_interest"] == Decimal("1000000.00")
    assert cdt["tax_withheld"] == Decimal("40000.00")
    assert cdt["net_interest"] == Decimal("960000.00")
    assert cdt["final_net_amount"] == Decimal("10960000.00")


def test_credit_card_underpayment_and_debt_avalanche_vs_snowball() -> None:
    under = svc.calculate_credit_card_payoff(
        balance=Decimal("5000"),
        annual_rate_percent=Decimal("24"),
        monthly_payment=Decimal("80"),  # < 100 monthly interest
    )
    assert under["can_pay_off"] is False
    assert under["months_to_payoff"] == 0

    normal = svc.calculate_credit_card_payoff(
        balance=Decimal("3000"),
        annual_rate_percent=Decimal("18"),
        monthly_payment=Decimal("200"),
    )
    assert normal["can_pay_off"] is True
    assert normal["months_to_payoff"] == 18

    debt_res = svc.calculate_debt_payoff(
        debts=[
            {"name": "Card A", "balance": Decimal("2000"), "annual_rate_percent": Decimal("10"), "min_payment": Decimal("60")},
            {"name": "Card B", "balance": Decimal("5000"), "annual_rate_percent": Decimal("28"), "min_payment": Decimal("150")},
        ],
        extra_monthly_payment=Decimal("200"),
    )
    assert debt_res["avalanche_total_interest"] < debt_res["snowball_total_interest"]
    assert debt_res["interest_saved_with_avalanche"] > Decimal("0")


def test_ear_apr_converter_and_vat_add_remove() -> None:
    ear = svc.calculate_ear_apr_converter(
        input_rate_percent=Decimal("12"),
        rate_type="nominal_annual",
        compounding_per_year=12,
    )
    # (1 + 0.01)^12 - 1 = 12.6825%
    assert ear["effective_annual_rate_percent"] == Decimal("12.6825")
    assert ear["monthly_effective_rate_percent"] == Decimal("1.0000")

    vat_add = svc.calculate_vat_tax(amount=Decimal("1000"), tax_rate_percent=Decimal("19"), mode="add")
    assert vat_add["tax_amount"] == Decimal("190.00")
    assert vat_add["gross_amount"] == Decimal("1190.00")

    vat_rem = svc.calculate_vat_tax(amount=Decimal("1190"), tax_rate_percent=Decimal("19"), mode="remove")
    assert vat_rem["net_amount"] == Decimal("1000.00")
    assert vat_rem["tax_amount"] == Decimal("190.00")


def test_crypto_fractional_precision_and_kelly_criterion() -> None:
    crypto = svc.calculate_crypto_profit(
        investment_amount=Decimal("1000"),
        buy_price=Decimal("50000"),
        sell_price=Decimal("75000"),
        buy_fee_percent=Decimal("0.10"),
        sell_fee_percent=Decimal("0.10"),
        tax_rate_percent=Decimal("15"),
    )
    assert crypto["coins_acquired"] == Decimal("0.01998000")
    assert crypto["net_profit"] > Decimal("420")
    assert crypto["break_even_sell_price"] > Decimal("50000")

    kelly = svc.calculate_risk_of_ruin(
        win_rate_percent=Decimal("55"),
        average_win_amount=Decimal("200"),
        average_loss_amount=Decimal("100"),
        risk_per_trade_percent=Decimal("2"),
    )
    assert kelly["reward_to_risk_ratio"] == Decimal("2.0000")
    assert kelly["expectancy_per_trade"] == Decimal("65.00")
    assert kelly["full_kelly_percent"] == Decimal("32.5000")
    assert kelly["edge_status"] == "POSITIVE_EDGE"


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("url_name", "payload"),
    [
        ("calc-rule-of-72", {"annual_rate_percent": "8", "initial_amount": "10000"}),
        ("calc-cd-fixed-deposit", {"principal": "5000000", "annual_effective_rate_percent": "10.5", "term_days": 180}),
        ("calc-portfolio-rebalance", {"holdings": [{"name": "SPY", "current_value": "7000", "target_percent": "60"}, {"name": "BND", "current_value": "3000", "target_percent": "40"}], "new_contribution": "1000"}),
        ("calc-credit-card-payoff", {"balance": "4000", "annual_rate_percent": "22", "monthly_payment": "200"}),
        ("calc-auto-loan", {"vehicle_price": "30000", "down_payment": "5000", "annual_rate_percent": "7.5", "term_months": 60}),
        ("calc-debt-payoff", {"debts": [{"name": "Card", "balance": "3000", "annual_rate_percent": "24", "min_payment": "100"}], "extra_monthly_payment": "150"}),
        ("calc-ear-apr-converter", {"input_rate_percent": "12", "rate_type": "nominal_annual", "compounding_per_year": 12}),
        ("calc-loan-comparison", {"principal": "20000", "rate_a_percent": "8.5", "term_months_a": 48, "rate_b_percent": "7.5", "term_months_b": 60}),
        ("calc-rental-yield", {"property_price": "250000", "down_payment": "50000", "monthly_rent": "2200", "annual_operating_expenses": "4800", "monthly_mortgage_payment": "1200"}),
        ("calc-rent-vs-buy", {"home_price": "350000", "monthly_rent": "2000", "horizon_years": 10}),
        ("calc-mortgage-refinance", {"remaining_balance": "240000", "current_rate_percent": "7.2", "remaining_months": 300, "new_rate_percent": "5.8", "new_term_months": 300, "closing_costs": "4500"}),
        ("calc-budget-50-30-20", {"monthly_net_income": "4000"}),
        ("calc-net-worth", {"cash_and_savings": "15000", "investments": "45000", "mortgage_debt": "20000"}),
        ("calc-fire-number", {"annual_expenses": "36000", "current_portfolio": "100000", "annual_savings": "24000"}),
        ("calc-crypto-profit", {"investment_amount": "2000", "buy_price": "60000", "sell_price": "90000"}),
        ("calc-stock-average-price", {"lots": [{"shares": "10", "price": "150"}, {"shares": "5", "price": "180"}], "current_price": "200"}),
        ("calc-risk-of-ruin", {"win_rate_percent": "55", "average_win_amount": "250", "average_loss_amount": "100"}),
        ("calc-profit-margin", {"cost": "60", "revenue": "100", "operating_expenses": "10", "tax_rate_percent": "20"}),
        ("calc-vat-tax", {"amount": "1000", "tax_rate_percent": "19", "mode": "add"}),
        ("calc-capital-gains-tax", {"buy_price": "100", "sell_price": "150", "quantity": "20", "fees": "10", "tax_rate_percent": "15"}),
        ("calc-hourly-salary", {"amount": "5000", "period": "monthly", "deductions_percent": "18"}),
    ],
)
def test_all_21_extended_calculator_endpoints_return_200(url_name: str, payload: dict) -> None:
    client = APIClient()
    res = client.post(reverse(url_name), payload, format="json")
    assert res.status_code == 200, f"{url_name} failed: {res.data}"
