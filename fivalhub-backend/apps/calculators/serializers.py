from decimal import Decimal

from rest_framework import serializers

from apps.calculators.models import SavedCalculation


def _money_field(**kwargs):
    return serializers.DecimalField(
        max_digits=20,
        decimal_places=2,
        coerce_to_string=True,
        **kwargs,
    )


def _pct_field(**kwargs):
    return serializers.DecimalField(
        max_digits=12,
        decimal_places=4,
        coerce_to_string=True,
        **kwargs,
    )


def _unit_field(**kwargs):
    return serializers.DecimalField(
        max_digits=24,
        decimal_places=8,
        coerce_to_string=True,
        **kwargs,
    )


class CompoundInterestRequestSerializer(serializers.Serializer):
    principal = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0")
    )
    monthly_contribution = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    annual_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("1000")
    )
    years = serializers.IntegerField(min_value=0, max_value=100)
    compounding_per_year = serializers.ChoiceField(choices=[1, 2, 4, 12, 365], default=12)


class CompoundInterestYearSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    balance = _money_field()
    contributed = _money_field()
    interest_earned = _money_field()


class CompoundInterestResponseSerializer(serializers.Serializer):
    final_balance = _money_field()
    total_contributed = _money_field()
    total_interest = _money_field()
    schedule = CompoundInterestYearSerializer(many=True)


class LoanRequestSerializer(serializers.Serializer):
    principal = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    annual_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("500")
    )
    term_months = serializers.IntegerField(min_value=1, max_value=600)


class LoanMonthSerializer(serializers.Serializer):
    month = serializers.IntegerField()
    payment = _money_field()
    principal = _money_field()
    interest = _money_field()
    remaining_balance = _money_field()


class LoanResponseSerializer(serializers.Serializer):
    monthly_payment = _money_field()
    total_payment = _money_field()
    total_interest = _money_field()
    schedule = LoanMonthSerializer(many=True)


class InvestmentReturnRequestSerializer(serializers.Serializer):
    initial_investment = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    final_value = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0")
    )
    years = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("200")
    )
    dividends = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )


class InvestmentReturnResponseSerializer(serializers.Serializer):
    total_final_value = _money_field()
    net_profit = _money_field()
    roi_percent = _pct_field()
    cagr_percent = _pct_field(allow_null=True)


class InflationRequestSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    annual_inflation_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("500")
    )
    years = serializers.IntegerField(min_value=0, max_value=100)


class InflationResponseSerializer(serializers.Serializer):
    future_equivalent_amount = _money_field()
    real_purchasing_power = _money_field()
    purchasing_power_loss_percent = _pct_field()


class DividendRequestSerializer(serializers.Serializer):
    initial_investment = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    dividend_yield_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100")
    )
    annual_dividend_growth_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("0")
    )
    years = serializers.IntegerField(min_value=0, max_value=100)
    reinvest_dividends = serializers.BooleanField(default=False)


class DividendYearSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    annual_dividend = _money_field()
    cumulative_dividends = _money_field()
    portfolio_value = _money_field()


class DividendResponseSerializer(serializers.Serializer):
    final_annual_dividend = _money_field()
    total_dividends_received = _money_field()
    final_portfolio_value = _money_field()
    yield_on_cost_percent = _pct_field()
    schedule = DividendYearSerializer(many=True)


class DCARequestSerializer(serializers.Serializer):
    contribution_per_period = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    prices = serializers.ListField(
        child=serializers.DecimalField(
            max_digits=20, decimal_places=8, min_value=Decimal("0.00000001")
        ),
        min_length=1,
        max_length=360,
    )


class DCAPeriodSerializer(serializers.Serializer):
    period = serializers.IntegerField()
    price = _unit_field()
    units_bought = _unit_field()
    cumulative_units = _unit_field()
    average_cost = _unit_field()
    portfolio_value = _money_field()


class DCAResponseSerializer(serializers.Serializer):
    total_invested = _money_field()
    total_units = _unit_field()
    average_cost = _unit_field()
    final_value = _money_field()
    net_profit = _money_field()
    roi_percent = _pct_field()
    schedule = DCAPeriodSerializer(many=True)


class MortgageRequestSerializer(serializers.Serializer):
    home_price = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    down_payment = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    annual_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100")
    )
    term_years = serializers.IntegerField(min_value=1, max_value=50)
    annual_property_tax = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    annual_insurance = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    monthly_hoa = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )

    def validate(self, attrs):
        if attrs["down_payment"] > attrs["home_price"]:
            raise serializers.ValidationError(
                {"down_payment": "Down payment cannot exceed home price."}
            )
        return attrs


class MortgageYearSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    principal_paid = _money_field()
    interest_paid = _money_field()
    remaining_balance = _money_field()


class MortgageResponseSerializer(serializers.Serializer):
    loan_amount = _money_field()
    down_payment_percent = _pct_field()
    monthly_principal_interest = _money_field()
    monthly_tax_insurance_hoa = _money_field()
    total_monthly_payment = _money_field()
    total_interest = _money_field()
    total_cost = _money_field()
    schedule = MortgageYearSerializer(many=True)


class RetirementRequestSerializer(serializers.Serializer):
    current_age = serializers.IntegerField(min_value=1, max_value=100)
    retirement_age = serializers.IntegerField(min_value=1, max_value=110)
    current_savings = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    monthly_contribution = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    annual_return_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100")
    )
    annual_inflation_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("0")
    )
    desired_annual_income = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    safe_withdrawal_rate_percent = serializers.DecimalField(
        max_digits=8,
        decimal_places=4,
        min_value=Decimal("0.1000"),
        max_value=Decimal("25.0000"),
        default=Decimal("4.0000"),
    )

    def validate(self, attrs):
        if attrs["retirement_age"] < attrs["current_age"]:
            raise serializers.ValidationError(
                {"retirement_age": "Retirement age must be greater than or equal to current age."}
            )
        return attrs


class RetirementYearSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    age = serializers.IntegerField()
    nominal_balance = _money_field()
    real_balance = _money_field()


class RetirementResponseSerializer(serializers.Serializer):
    years_to_retirement = serializers.IntegerField()
    projected_nominal_balance = _money_field()
    projected_real_balance = _money_field()
    fire_target_number = _money_field()
    sustainable_annual_withdrawal = _money_field()
    sustainable_monthly_withdrawal = _money_field()
    funding_gap = _money_field()
    is_on_track = serializers.BooleanField()
    schedule = RetirementYearSerializer(many=True)


class SavingsGoalRequestSerializer(serializers.Serializer):
    target_amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    current_savings = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    annual_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("0")
    )
    years = serializers.IntegerField(min_value=0, max_value=100)


class SavingsGoalResponseSerializer(serializers.Serializer):
    required_monthly_contribution = _money_field()
    total_contributions = _money_field()
    total_interest_earned = _money_field()
    future_value_of_current_savings = _money_field()
    is_already_funded = serializers.BooleanField()


class EmergencyFundRequestSerializer(serializers.Serializer):
    monthly_essential_expenses = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    target_months = serializers.IntegerField(min_value=1, max_value=60, default=6)
    current_emergency_savings = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )
    monthly_savings_capacity = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )


class EmergencyFundResponseSerializer(serializers.Serializer):
    target_fund = _money_field()
    amount_remaining = _money_field()
    coverage_months_current = _money_field()
    months_to_goal = _money_field(allow_null=True)
    funding_progress_percent = _pct_field()


class CurrencyConversionRequestSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    exchange_rate = serializers.DecimalField(
        max_digits=20, decimal_places=8, min_value=Decimal("0.00000001")
    )
    fee_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("0")
    )
    fixed_fee = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0")
    )


class CurrencyConversionResponseSerializer(serializers.Serializer):
    gross_converted_amount = _money_field()
    percentage_fee_amount = _money_field()
    fixed_fee_amount = _money_field()
    total_fee_in_source = _money_field()
    net_source_amount = _money_field()
    net_converted_amount = _money_field()
    effective_exchange_rate = _unit_field()


class BreakEvenRequestSerializer(serializers.Serializer):
    fixed_costs = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0")
    )
    variable_cost_per_unit = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0")
    )
    price_per_unit = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )

    def validate(self, attrs):
        if attrs["price_per_unit"] <= attrs["variable_cost_per_unit"]:
            raise serializers.ValidationError(
                {"price_per_unit": "Price per unit must be greater than variable cost per unit."}
            )
        return attrs


class BreakEvenResponseSerializer(serializers.Serializer):
    contribution_margin_per_unit = _money_field()
    contribution_margin_ratio_percent = _pct_field()
    break_even_units = _unit_field()
    break_even_revenue = _money_field()


class PositionSizeRequestSerializer(serializers.Serializer):
    account_balance = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    risk_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0.0100"), max_value=Decimal("100")
    )
    entry_price = serializers.DecimalField(
        max_digits=20, decimal_places=8, min_value=Decimal("0.00000001")
    )
    stop_loss_price = serializers.DecimalField(
        max_digits=20, decimal_places=8, min_value=Decimal("0.00000001")
    )
    target_price = serializers.DecimalField(
        max_digits=20,
        decimal_places=8,
        min_value=Decimal("0.00000001"),
        required=False,
        allow_null=True,
        default=None,
    )

    def validate(self, attrs):
        if attrs["entry_price"] == attrs["stop_loss_price"]:
            raise serializers.ValidationError(
                {"stop_loss_price": "Stop-loss price must differ from entry price."}
            )
        return attrs


class PositionSizeResponseSerializer(serializers.Serializer):
    risk_amount = _money_field()
    risk_per_unit = _unit_field()
    position_units = _unit_field()
    position_value = _money_field()
    position_percent_of_account = _pct_field()
    potential_profit = _money_field(allow_null=True)
    risk_reward_ratio = _pct_field(allow_null=True)


class RealReturnRequestSerializer(serializers.Serializer):
    nominal_return_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("-99.9900"), max_value=Decimal("1000")
    )
    inflation_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("-50.0000"), max_value=Decimal("500")
    )
    tax_rate_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, min_value=Decimal("0"), max_value=Decimal("100"), default=Decimal("0")
    )
    initial_investment = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01"), default=Decimal("10000.00")
    )
    years = serializers.IntegerField(min_value=0, max_value=100, default=1)


class RealReturnResponseSerializer(serializers.Serializer):
    after_tax_nominal_return_percent = _pct_field()
    real_return_percent = _pct_field()
    nominal_final_value = _money_field()
    after_tax_final_value = _money_field()
    real_final_value = _money_field()


class SavedCalculationCreateSerializer(serializers.Serializer):
    calculator_type = serializers.ChoiceField(choices=SavedCalculation.CalculatorType.choices)
    title = serializers.CharField(max_length=160, trim_whitespace=True)
    input_parameters = serializers.DictField()

    def validate_title(self, value: str) -> str:
        if not value:
            raise serializers.ValidationError("Title cannot be empty.")
        return value


class SavedCalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedCalculation
        fields = [
            "id",
            "calculator_type",
            "title",
            "input_parameters",
            "result",
            "created_at",
        ]
        read_only_fields = fields
