from decimal import Decimal

from rest_framework import serializers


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
