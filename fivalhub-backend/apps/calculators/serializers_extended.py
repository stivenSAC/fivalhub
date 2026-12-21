from decimal import Decimal

from rest_framework import serializers


# --- 15. Rule of 72 ---
class RuleOf72RequestSerializer(serializers.Serializer):
    annual_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0.01"), max_value=Decimal("200")
    )
    initial_amount = serializers.DecimalField(
        max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("10000.00")
    )


class RuleOf72ResponseSerializer(serializers.Serializer):
    rule_of_72_years = serializers.DecimalField(max_digits=12, decimal_places=2)
    exact_doubling_years = serializers.DecimalField(max_digits=12, decimal_places=2)
    tripling_years = serializers.DecimalField(max_digits=12, decimal_places=2)
    approximation_difference_years = serializers.DecimalField(max_digits=12, decimal_places=4)
    doubled_amount = serializers.DecimalField(max_digits=18, decimal_places=2)


# --- 16. CD / Fixed Deposit (CDT) ---
class CDFixedDepositRequestSerializer(serializers.Serializer):
    principal = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    annual_effective_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100")
    )
    term_days = serializers.IntegerField(min_value=1, max_value=3650)
    withholding_tax_percent = serializers.DecimalField(
        max_digits=6, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("60"), default=Decimal("4.0000")
    )
    day_count_basis = serializers.ChoiceField(choices=[360, 365], default=365)


class CDFixedDepositResponseSerializer(serializers.Serializer):
    gross_interest = serializers.DecimalField(max_digits=18, decimal_places=2)
    tax_withheld = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_interest = serializers.DecimalField(max_digits=18, decimal_places=2)
    final_net_amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_effective_annual_rate_percent = serializers.DecimalField(max_digits=12, decimal_places=4)


# --- 17. Portfolio Rebalancing ---
class RebalanceHoldingInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=80)
    current_value = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"))
    target_percent = serializers.DecimalField(
        max_digits=7, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100")
    )


class PortfolioRebalanceRequestSerializer(serializers.Serializer):
    holdings = RebalanceHoldingInputSerializer(many=True, min_length=2, max_length=20)
    new_contribution = serializers.DecimalField(
        max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00")
    )

    def validate_holdings(self, value):
        total_pct = sum((item["target_percent"] for item in value), Decimal("0"))
        if abs(total_pct - Decimal("100")) > Decimal("0.05"):
            raise serializers.ValidationError("Target percentages must sum to 100%.")
        return value


class RebalanceActionItemSerializer(serializers.Serializer):
    name = serializers.CharField()
    current_value = serializers.DecimalField(max_digits=18, decimal_places=2)
    current_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    target_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    target_value = serializers.DecimalField(max_digits=18, decimal_places=2)
    trade_amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    action = serializers.CharField()


class PortfolioRebalanceResponseSerializer(serializers.Serializer):
    current_total_value = serializers.DecimalField(max_digits=18, decimal_places=2)
    new_total_value = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_to_buy = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_to_sell = serializers.DecimalField(max_digits=18, decimal_places=2)
    actions = RebalanceActionItemSerializer(many=True)


# --- 18. Credit Card Payoff ---
class CreditCardPayoffRequestSerializer(serializers.Serializer):
    balance = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    annual_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("120")
    )
    monthly_payment = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))


class CreditCardSchedulePointSerializer(serializers.Serializer):
    month = serializers.IntegerField()
    payment = serializers.DecimalField(max_digits=18, decimal_places=2)
    principal = serializers.DecimalField(max_digits=18, decimal_places=2)
    interest = serializers.DecimalField(max_digits=18, decimal_places=2)
    remaining_balance = serializers.DecimalField(max_digits=18, decimal_places=2)


class CreditCardPayoffResponseSerializer(serializers.Serializer):
    can_pay_off = serializers.BooleanField()
    months_to_payoff = serializers.IntegerField()
    years_to_payoff = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_paid = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_interest = serializers.DecimalField(max_digits=18, decimal_places=2)
    minimum_payment_to_reduce_balance = serializers.DecimalField(max_digits=18, decimal_places=2)
    schedule = CreditCardSchedulePointSerializer(many=True)


# --- 19. Auto Loan ---
class AutoLoanRequestSerializer(serializers.Serializer):
    vehicle_price = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    down_payment = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    trade_in_value = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    sales_tax_percent = serializers.DecimalField(
        max_digits=6, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("35"), default=Decimal("0.0000")
    )
    annual_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("60"), default=Decimal("8.5000")
    )
    term_months = serializers.IntegerField(min_value=1, max_value=120, default=60)


class AutoLoanResponseSerializer(serializers.Serializer):
    loan_amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    sales_tax_amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    monthly_payment = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_interest = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_loan_payments = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_vehicle_cost = serializers.DecimalField(max_digits=18, decimal_places=2)


# --- 20. Debt Payoff (Avalanche vs Snowball) ---
class DebtItemInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=80)
    balance = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    annual_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100")
    )
    min_payment = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))


class DebtPayoffRequestSerializer(serializers.Serializer):
    debts = DebtItemInputSerializer(many=True, min_length=1, max_length=15)
    extra_monthly_payment = serializers.DecimalField(
        max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00")
    )


class DebtPayoffResponseSerializer(serializers.Serializer):
    total_initial_debt = serializers.DecimalField(max_digits=18, decimal_places=2)
    avalanche_months = serializers.IntegerField()
    avalanche_total_interest = serializers.DecimalField(max_digits=18, decimal_places=2)
    avalanche_total_paid = serializers.DecimalField(max_digits=18, decimal_places=2)
    snowball_months = serializers.IntegerField()
    snowball_total_interest = serializers.DecimalField(max_digits=18, decimal_places=2)
    snowball_total_paid = serializers.DecimalField(max_digits=18, decimal_places=2)
    interest_saved_with_avalanche = serializers.DecimalField(max_digits=18, decimal_places=2)
    months_saved_with_avalanche = serializers.IntegerField()


# --- 21. EAR / APR Converter ---
class EARAPRConverterRequestSerializer(serializers.Serializer):
    input_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("200")
    )
    rate_type = serializers.ChoiceField(
        choices=["nominal_annual", "effective_annual", "periodic"],
        default="nominal_annual",
    )
    compounding_per_year = serializers.ChoiceField(choices=[1, 2, 4, 6, 12, 52, 365], default=12)


class EARAPRConverterResponseSerializer(serializers.Serializer):
    effective_annual_rate_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    nominal_annual_rate_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    periodic_rate_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    monthly_effective_rate_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    daily_effective_rate_percent = serializers.DecimalField(max_digits=12, decimal_places=4)


# --- 22. Loan Comparison ---
class LoanComparisonRequestSerializer(serializers.Serializer):
    principal = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    rate_a_percent = serializers.DecimalField(max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100"))
    term_months_a = serializers.IntegerField(min_value=1, max_value=600)
    fee_a = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    rate_b_percent = serializers.DecimalField(max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100"))
    term_months_b = serializers.IntegerField(min_value=1, max_value=600)
    fee_b = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))


class LoanComparisonResponseSerializer(serializers.Serializer):
    monthly_payment_a = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_interest_a = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_cost_a = serializers.DecimalField(max_digits=18, decimal_places=2)
    monthly_payment_b = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_interest_b = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_cost_b = serializers.DecimalField(max_digits=18, decimal_places=2)
    monthly_difference = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_savings = serializers.DecimalField(max_digits=18, decimal_places=2)
    recommended_option = serializers.CharField()


# --- 23. Rental Yield & Cap Rate ---
class RentalYieldRequestSerializer(serializers.Serializer):
    property_price = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    down_payment = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"))
    closing_costs = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    monthly_rent = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    vacancy_rate_percent = serializers.DecimalField(
        max_digits=6, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("50"), default=Decimal("5.0000")
    )
    annual_operating_expenses = serializers.DecimalField(
        max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00")
    )
    monthly_mortgage_payment = serializers.DecimalField(
        max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00")
    )


class RentalYieldResponseSerializer(serializers.Serializer):
    gross_annual_rent = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_operating_income = serializers.DecimalField(max_digits=18, decimal_places=2)
    monthly_cash_flow = serializers.DecimalField(max_digits=18, decimal_places=2)
    annual_cash_flow = serializers.DecimalField(max_digits=18, decimal_places=2)
    gross_rental_yield_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    cap_rate_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    cash_on_cash_return_percent = serializers.DecimalField(max_digits=12, decimal_places=4)


# --- 24. Rent vs. Buy ---
class RentVsBuyRequestSerializer(serializers.Serializer):
    home_price = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("1000"))
    down_payment_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("20.00")
    )
    mortgage_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("30"), default=Decimal("6.5000")
    )
    mortgage_term_years = serializers.IntegerField(min_value=1, max_value=40, default=30)
    annual_home_appreciation_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("-10"), max_value=Decimal("20"), default=Decimal("3.50")
    )
    annual_ownership_cost_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("10"), default=Decimal("1.50")
    )
    monthly_rent = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("1"), default=Decimal("1800.00"))
    annual_rent_increase_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("20"), default=Decimal("3.00")
    )
    investment_return_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("25"), default=Decimal("7.00")
    )
    horizon_years = serializers.IntegerField(min_value=1, max_value=40, default=10)


class RentVsBuyPointSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    buyer_net_worth = serializers.DecimalField(max_digits=18, decimal_places=2)
    renter_net_worth = serializers.DecimalField(max_digits=18, decimal_places=2)
    home_value = serializers.DecimalField(max_digits=18, decimal_places=2)


class RentVsBuyResponseSerializer(serializers.Serializer):
    buyer_net_worth = serializers.DecimalField(max_digits=18, decimal_places=2)
    renter_net_worth = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_advantage = serializers.DecimalField(max_digits=18, decimal_places=2)
    recommended_choice = serializers.CharField()
    break_even_year = serializers.IntegerField(allow_null=True)
    total_buy_outflow = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_rent_outflow = serializers.DecimalField(max_digits=18, decimal_places=2)
    schedule = RentVsBuyPointSerializer(many=True)


# --- 25. Mortgage Refinance ---
class MortgageRefinanceRequestSerializer(serializers.Serializer):
    remaining_balance = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("100"))
    current_rate_percent = serializers.DecimalField(max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("30"))
    remaining_months = serializers.IntegerField(min_value=1, max_value=480)
    new_rate_percent = serializers.DecimalField(max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("30"))
    new_term_months = serializers.IntegerField(min_value=1, max_value=480)
    closing_costs = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))


class MortgageRefinanceResponseSerializer(serializers.Serializer):
    current_monthly_payment = serializers.DecimalField(max_digits=18, decimal_places=2)
    new_monthly_payment = serializers.DecimalField(max_digits=18, decimal_places=2)
    monthly_savings = serializers.DecimalField(max_digits=18, decimal_places=2)
    break_even_months = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True)
    lifetime_interest_savings = serializers.DecimalField(max_digits=18, decimal_places=2)
    lifetime_net_savings = serializers.DecimalField(max_digits=18, decimal_places=2)
    is_worth_refinancing = serializers.BooleanField()


# --- 26. 50/30/20 Budget ---
class Budget503020RequestSerializer(serializers.Serializer):
    monthly_net_income = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    needs_percent = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("50.00"))
    wants_percent = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("30.00"))
    savings_percent = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("20.00"))

    def validate(self, attrs):
        total = attrs["needs_percent"] + attrs["wants_percent"] + attrs["savings_percent"]
        if abs(total - Decimal("100")) > Decimal("0.05"):
            raise serializers.ValidationError("Needs, wants, and savings percentages must sum to 100%.")
        return attrs


class Budget503020ResponseSerializer(serializers.Serializer):
    monthly_needs = serializers.DecimalField(max_digits=18, decimal_places=2)
    monthly_wants = serializers.DecimalField(max_digits=18, decimal_places=2)
    monthly_savings = serializers.DecimalField(max_digits=18, decimal_places=2)
    annual_needs = serializers.DecimalField(max_digits=18, decimal_places=2)
    annual_wants = serializers.DecimalField(max_digits=18, decimal_places=2)
    annual_savings = serializers.DecimalField(max_digits=18, decimal_places=2)


# --- 27. Net Worth ---
class NetWorthRequestSerializer(serializers.Serializer):
    cash_and_savings = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    investments = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    crypto = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    real_estate = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    other_assets = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    mortgage_debt = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    credit_card_debt = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    other_loans = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))


class NetWorthResponseSerializer(serializers.Serializer):
    total_assets = serializers.DecimalField(max_digits=18, decimal_places=2)
    total_liabilities = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_worth = serializers.DecimalField(max_digits=18, decimal_places=2)
    liquid_net_worth = serializers.DecimalField(max_digits=18, decimal_places=2)
    debt_to_asset_ratio_percent = serializers.DecimalField(max_digits=12, decimal_places=4)


# --- 28. FIRE Number ---
class FIRENumberRequestSerializer(serializers.Serializer):
    annual_expenses = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("1"))
    current_portfolio = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    annual_savings = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    expected_real_return_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("25"), default=Decimal("5.00")
    )
    safe_withdrawal_rate_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("1.00"), max_value=Decimal("10.00"), default=Decimal("4.00")
    )


class FIRENumberPointSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    portfolio_value = serializers.DecimalField(max_digits=18, decimal_places=2)
    fire_target = serializers.DecimalField(max_digits=18, decimal_places=2)


class FIRENumberResponseSerializer(serializers.Serializer):
    fire_number = serializers.DecimalField(max_digits=18, decimal_places=2)
    lean_fire_number = serializers.DecimalField(max_digits=18, decimal_places=2)
    fat_fire_number = serializers.DecimalField(max_digits=18, decimal_places=2)
    current_progress_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    years_to_fire = serializers.IntegerField(allow_null=True)
    schedule = FIRENumberPointSerializer(many=True)


# --- 29. Crypto Profit & Fee ---
class CryptoProfitRequestSerializer(serializers.Serializer):
    investment_amount = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    buy_price = serializers.DecimalField(max_digits=20, decimal_places=8, min_value=Decimal("0.00000001"))
    sell_price = serializers.DecimalField(max_digits=20, decimal_places=8, min_value=Decimal("0.00000001"))
    buy_fee_percent = serializers.DecimalField(
        max_digits=6, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("25"), default=Decimal("0.1000")
    )
    sell_fee_percent = serializers.DecimalField(
        max_digits=6, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("25"), default=Decimal("0.1000")
    )
    tax_rate_percent = serializers.DecimalField(
        max_digits=6, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("60"), default=Decimal("0.0000")
    )


class CryptoProfitResponseSerializer(serializers.Serializer):
    coins_acquired = serializers.DecimalField(max_digits=24, decimal_places=8)
    total_fees = serializers.DecimalField(max_digits=18, decimal_places=2)
    gross_exit_value = serializers.DecimalField(max_digits=18, decimal_places=2)
    tax_amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_profit = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_roi_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    break_even_sell_price = serializers.DecimalField(max_digits=24, decimal_places=8)


# --- 30. Stock Average Cost ---
class StockLotInputSerializer(serializers.Serializer):
    shares = serializers.DecimalField(max_digits=20, decimal_places=8, min_value=Decimal("0.00000001"))
    price = serializers.DecimalField(max_digits=20, decimal_places=8, min_value=Decimal("0.00000001"))


class StockAveragePriceRequestSerializer(serializers.Serializer):
    lots = StockLotInputSerializer(many=True, min_length=1, max_length=25)
    current_price = serializers.DecimalField(
        max_digits=20, decimal_places=8, min_value=Decimal("0.00000001"), required=False, allow_null=True
    )


class StockAveragePriceResponseSerializer(serializers.Serializer):
    total_shares = serializers.DecimalField(max_digits=24, decimal_places=8)
    total_cost = serializers.DecimalField(max_digits=18, decimal_places=2)
    average_price = serializers.DecimalField(max_digits=24, decimal_places=8)
    current_value = serializers.DecimalField(max_digits=18, decimal_places=2, allow_null=True)
    unrealized_pnl = serializers.DecimalField(max_digits=18, decimal_places=2, allow_null=True)
    unrealized_pnl_percent = serializers.DecimalField(max_digits=12, decimal_places=4, allow_null=True)


# --- 31. Risk of Ruin / Expectancy & Kelly ---
class RiskOfRuinRequestSerializer(serializers.Serializer):
    win_rate_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("1"), max_value=Decimal("99")
    )
    average_win_amount = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    average_loss_amount = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    risk_per_trade_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0.05"), max_value=Decimal("50"), default=Decimal("1.00")
    )


class RiskOfRuinResponseSerializer(serializers.Serializer):
    reward_to_risk_ratio = serializers.DecimalField(max_digits=12, decimal_places=4)
    expectancy_per_trade = serializers.DecimalField(max_digits=18, decimal_places=2)
    expectancy_in_r = serializers.DecimalField(max_digits=12, decimal_places=4)
    profit_factor = serializers.DecimalField(max_digits=12, decimal_places=4)
    full_kelly_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    half_kelly_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    edge_status = serializers.CharField()


# --- 32. Profit Margin & Markup ---
class ProfitMarginRequestSerializer(serializers.Serializer):
    cost = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"))
    revenue = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    operating_expenses = serializers.DecimalField(
        max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00")
    )
    tax_rate_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("60"), default=Decimal("0.00")
    )


class ProfitMarginResponseSerializer(serializers.Serializer):
    gross_profit = serializers.DecimalField(max_digits=18, decimal_places=2)
    gross_margin_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    markup_percent = serializers.DecimalField(max_digits=12, decimal_places=4)
    net_profit = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_margin_percent = serializers.DecimalField(max_digits=12, decimal_places=4)


# --- 33. VAT / Sales Tax ---
class VATTaxRequestSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    tax_rate_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("60"), default=Decimal("19.00")
    )
    mode = serializers.ChoiceField(choices=["add", "remove"], default="add")


class VATTaxResponseSerializer(serializers.Serializer):
    net_amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    tax_amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    gross_amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    effective_tax_rate_percent = serializers.DecimalField(max_digits=12, decimal_places=4)


# --- 34. Capital Gains Tax ---
class CapitalGainsTaxRequestSerializer(serializers.Serializer):
    buy_price = serializers.DecimalField(max_digits=20, decimal_places=4, min_value=Decimal("0.0001"))
    sell_price = serializers.DecimalField(max_digits=20, decimal_places=4, min_value=Decimal("0.0001"))
    quantity = serializers.DecimalField(max_digits=20, decimal_places=8, min_value=Decimal("0.00000001"))
    fees = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00"))
    tax_rate_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("60"), default=Decimal("15.00")
    )


class CapitalGainsTaxResponseSerializer(serializers.Serializer):
    total_cost_basis = serializers.DecimalField(max_digits=18, decimal_places=2)
    gross_proceeds = serializers.DecimalField(max_digits=18, decimal_places=2)
    taxable_gain = serializers.DecimalField(max_digits=18, decimal_places=2)
    tax_owed = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_after_tax_profit = serializers.DecimalField(max_digits=18, decimal_places=2)
    after_tax_roi_percent = serializers.DecimalField(max_digits=12, decimal_places=4)


# --- 35. Salary & Hourly Rate Converter ---
class HourlySalaryRequestSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal("0.01"))
    period = serializers.ChoiceField(choices=["hourly", "weekly", "monthly", "annual"], default="monthly")
    hours_per_week = serializers.DecimalField(
        max_digits=5, decimal_places=2, min_value=Decimal("1"), max_value=Decimal("168"), default=Decimal("40.00")
    )
    weeks_per_year = serializers.DecimalField(
        max_digits=5, decimal_places=2, min_value=Decimal("1"), max_value=Decimal("52"), default=Decimal("52.00")
    )
    deductions_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, min_value=Decimal("0"), max_value=Decimal("70"), default=Decimal("15.00")
    )


class HourlySalaryResponseSerializer(serializers.Serializer):
    gross_hourly = serializers.DecimalField(max_digits=18, decimal_places=2)
    gross_monthly = serializers.DecimalField(max_digits=18, decimal_places=2)
    gross_biweekly = serializers.DecimalField(max_digits=18, decimal_places=2)
    gross_annual = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_hourly = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_monthly = serializers.DecimalField(max_digits=18, decimal_places=2)
    net_annual = serializers.DecimalField(max_digits=18, decimal_places=2)
