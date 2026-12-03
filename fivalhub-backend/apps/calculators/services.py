from decimal import ROUND_HALF_UP, Decimal, localcontext

from django.db import transaction

from apps.calculators.models import SavedCalculation

MONEY_QUANT = Decimal("0.01")
PCT_QUANT = Decimal("0.0001")
UNIT_QUANT = Decimal("0.00000001")
HUNDRED = Decimal("100")
TWELVE = Decimal("12")
ONE = Decimal("1")
ZERO = Decimal("0")


def _q_money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)


def _q_pct(value: Decimal) -> Decimal:
    return value.quantize(PCT_QUANT, rounding=ROUND_HALF_UP)


def _q_unit(value: Decimal) -> Decimal:
    return value.quantize(UNIT_QUANT, rounding=ROUND_HALF_UP)


def _decimal_pow(base: Decimal, exponent: Decimal) -> Decimal:
    """Compute base ** exponent using pure Decimal arithmetic (zero float)."""
    if exponent == ZERO:
        return ONE
    if base == ZERO:
        return ZERO
    with localcontext() as ctx:
        ctx.prec = 34
        return (base.ln() * exponent).exp()


def calculate_compound_interest(
    *,
    principal: Decimal,
    monthly_contribution: Decimal,
    annual_rate_percent: Decimal,
    years: int,
    compounding_per_year: int = 12,
) -> dict:
    rate = annual_rate_percent / HUNDRED
    balance = principal
    total_contributed = principal
    schedule: list[dict] = []

    if years == 0:
        return {
            "final_balance": _q_money(balance),
            "total_contributed": _q_money(total_contributed),
            "total_interest": _q_money(ZERO),
            "schedule": [
                {
                    "year": 0,
                    "balance": _q_money(balance),
                    "contributed": _q_money(total_contributed),
                    "interest_earned": _q_money(ZERO),
                }
            ],
        }

    periods_per_year = Decimal(compounding_per_year)
    period_rate = rate / periods_per_year
    contribution_per_period = (monthly_contribution * Decimal(12)) / periods_per_year

    for year in range(1, years + 1):
        for _ in range(compounding_per_year):
            balance = balance * (ONE + period_rate) + contribution_per_period
            total_contributed += contribution_per_period

        interest_so_far = balance - total_contributed
        schedule.append(
            {
                "year": year,
                "balance": _q_money(balance),
                "contributed": _q_money(total_contributed),
                "interest_earned": _q_money(interest_so_far),
            }
        )

    return {
        "final_balance": _q_money(balance),
        "total_contributed": _q_money(total_contributed),
        "total_interest": _q_money(balance - total_contributed),
        "schedule": schedule,
    }


def calculate_loan_amortization(
    *,
    principal: Decimal,
    annual_rate_percent: Decimal,
    term_months: int,
) -> dict:
    monthly_rate = (annual_rate_percent / HUNDRED) / Decimal(12)

    if monthly_rate == ZERO:
        monthly_payment = principal / Decimal(term_months)
    else:
        factor = (ONE + monthly_rate) ** term_months
        monthly_payment = principal * (monthly_rate * factor) / (factor - ONE)

    balance = principal
    total_interest = ZERO
    total_payment = ZERO
    schedule: list[dict] = []

    for month in range(1, term_months + 1):
        interest = balance * monthly_rate
        principal_paid = monthly_payment - interest
        if month == term_months or principal_paid > balance:
            principal_paid = balance
            actual_payment = principal_paid + interest
            balance = ZERO
        else:
            actual_payment = monthly_payment
            balance -= principal_paid

        total_interest += interest
        total_payment += actual_payment
        schedule.append(
            {
                "month": month,
                "payment": _q_money(actual_payment),
                "principal": _q_money(principal_paid),
                "interest": _q_money(interest),
                "remaining_balance": _q_money(balance),
            }
        )

    return {
        "monthly_payment": _q_money(monthly_payment),
        "total_payment": _q_money(total_payment),
        "total_interest": _q_money(total_interest),
        "schedule": schedule,
    }


def calculate_investment_return(
    *,
    initial_investment: Decimal,
    final_value: Decimal,
    years: Decimal,
    dividends: Decimal = ZERO,
) -> dict:
    total_final = final_value + dividends
    net_profit = total_final - initial_investment
    roi_percent = (net_profit / initial_investment) * HUNDRED

    cagr_percent: Decimal | None = None
    if years > ZERO and total_final > ZERO:
        ratio = total_final / initial_investment
        cagr_raw = (_decimal_pow(ratio, ONE / years) - ONE) * HUNDRED
        cagr_percent = _q_pct(cagr_raw)

    return {
        "total_final_value": _q_money(total_final),
        "net_profit": _q_money(net_profit),
        "roi_percent": _q_pct(roi_percent),
        "cagr_percent": cagr_percent,
    }


def calculate_inflation(
    *,
    amount: Decimal,
    annual_inflation_percent: Decimal,
    years: int,
) -> dict:
    rate = annual_inflation_percent / HUNDRED
    factor = (ONE + rate) ** years if years > 0 else ONE
    future_equivalent = amount * factor
    purchasing_power = amount / factor if factor > ZERO else ZERO
    loss_percent = ((amount - purchasing_power) / amount) * HUNDRED if amount > ZERO else ZERO

    return {
        "future_equivalent_amount": _q_money(future_equivalent),
        "real_purchasing_power": _q_money(purchasing_power),
        "purchasing_power_loss_percent": _q_pct(loss_percent),
    }


def calculate_dividend_projection(
    *,
    initial_investment: Decimal,
    dividend_yield_percent: Decimal,
    annual_dividend_growth_percent: Decimal,
    years: int,
    reinvest_dividends: bool = False,
) -> dict:
    yield_rate = dividend_yield_percent / HUNDRED
    growth_rate = annual_dividend_growth_percent / HUNDRED

    portfolio_value = initial_investment
    cumulative_dividends = ZERO
    schedule: list[dict] = []

    if years == 0:
        annual_div = portfolio_value * yield_rate
        return {
            "final_annual_dividend": _q_money(annual_div),
            "total_dividends_received": _q_money(ZERO),
            "final_portfolio_value": _q_money(portfolio_value),
            "yield_on_cost_percent": _q_pct(dividend_yield_percent),
            "schedule": [],
        }

    current_yield = yield_rate
    final_annual_dividend = ZERO

    for year in range(1, years + 1):
        if year > 1:
            current_yield = current_yield * (ONE + growth_rate)
        annual_dividend = portfolio_value * current_yield
        cumulative_dividends += annual_dividend
        if reinvest_dividends:
            portfolio_value += annual_dividend
        final_annual_dividend = annual_dividend
        schedule.append(
            {
                "year": year,
                "annual_dividend": _q_money(annual_dividend),
                "cumulative_dividends": _q_money(cumulative_dividends),
                "portfolio_value": _q_money(portfolio_value),
            }
        )

    yield_on_cost = (
        (final_annual_dividend / initial_investment) * HUNDRED
        if initial_investment > ZERO
        else ZERO
    )

    return {
        "final_annual_dividend": _q_money(final_annual_dividend),
        "total_dividends_received": _q_money(cumulative_dividends),
        "final_portfolio_value": _q_money(portfolio_value),
        "yield_on_cost_percent": _q_pct(yield_on_cost),
        "schedule": schedule,
    }


def calculate_dca(
    *,
    contribution_per_period: Decimal,
    prices: list[Decimal],
) -> dict:
    total_invested = ZERO
    total_units = ZERO
    schedule: list[dict] = []

    for idx, price in enumerate(prices, start=1):
        units_bought = contribution_per_period / price
        total_invested += contribution_per_period
        total_units += units_bought
        avg_cost = total_invested / total_units
        current_value = total_units * price
        schedule.append(
            {
                "period": idx,
                "price": _q_unit(price),
                "units_bought": _q_unit(units_bought),
                "cumulative_units": _q_unit(total_units),
                "average_cost": _q_unit(avg_cost),
                "portfolio_value": _q_money(current_value),
            }
        )

    final_price = prices[-1]
    final_value = total_units * final_price
    average_cost = total_invested / total_units
    net_profit = final_value - total_invested
    roi_percent = (net_profit / total_invested) * HUNDRED if total_invested > ZERO else ZERO

    return {
        "total_invested": _q_money(total_invested),
        "total_units": _q_unit(total_units),
        "average_cost": _q_unit(average_cost),
        "final_value": _q_money(final_value),
        "net_profit": _q_money(net_profit),
        "roi_percent": _q_pct(roi_percent),
        "schedule": schedule,
    }


def calculate_mortgage(
    *,
    home_price: Decimal,
    down_payment: Decimal,
    annual_rate_percent: Decimal,
    term_years: int,
    annual_property_tax: Decimal = ZERO,
    annual_insurance: Decimal = ZERO,
    monthly_hoa: Decimal = ZERO,
) -> dict:
    loan_amount = home_price - down_payment
    down_payment_percent = (down_payment / home_price) * HUNDRED
    term_months = term_years * 12
    monthly_tax_insurance_hoa = (
        (annual_property_tax / TWELVE) + (annual_insurance / TWELVE) + monthly_hoa
    )

    if loan_amount == ZERO:
        total_extras = monthly_tax_insurance_hoa * Decimal(term_months)
        return {
            "loan_amount": _q_money(ZERO),
            "down_payment_percent": _q_pct(down_payment_percent),
            "monthly_principal_interest": _q_money(ZERO),
            "monthly_tax_insurance_hoa": _q_money(monthly_tax_insurance_hoa),
            "total_monthly_payment": _q_money(monthly_tax_insurance_hoa),
            "total_interest": _q_money(ZERO),
            "total_cost": _q_money(down_payment + total_extras),
            "schedule": [],
        }

    monthly_rate = (annual_rate_percent / HUNDRED) / TWELVE
    if monthly_rate == ZERO:
        monthly_pi = loan_amount / Decimal(term_months)
    else:
        factor = (ONE + monthly_rate) ** term_months
        monthly_pi = loan_amount * (monthly_rate * factor) / (factor - ONE)

    balance = loan_amount
    total_interest = ZERO
    total_pi_paid = ZERO
    schedule: list[dict] = []

    for year in range(1, term_years + 1):
        yearly_principal = ZERO
        yearly_interest = ZERO
        for month_in_year in range(1, 13):
            month_idx = (year - 1) * 12 + month_in_year
            interest = balance * monthly_rate
            principal_paid = monthly_pi - interest
            if month_idx == term_months or principal_paid > balance:
                principal_paid = balance
                actual_payment = principal_paid + interest
                balance = ZERO
            else:
                actual_payment = monthly_pi
                balance -= principal_paid

            yearly_principal += principal_paid
            yearly_interest += interest
            total_interest += interest
            total_pi_paid += actual_payment

        schedule.append(
            {
                "year": year,
                "principal_paid": _q_money(yearly_principal),
                "interest_paid": _q_money(yearly_interest),
                "remaining_balance": _q_money(balance),
            }
        )

    total_monthly_payment = monthly_pi + monthly_tax_insurance_hoa
    total_cost = down_payment + total_pi_paid + (monthly_tax_insurance_hoa * Decimal(term_months))

    return {
        "loan_amount": _q_money(loan_amount),
        "down_payment_percent": _q_pct(down_payment_percent),
        "monthly_principal_interest": _q_money(monthly_pi),
        "monthly_tax_insurance_hoa": _q_money(monthly_tax_insurance_hoa),
        "total_monthly_payment": _q_money(total_monthly_payment),
        "total_interest": _q_money(total_interest),
        "total_cost": _q_money(total_cost),
        "schedule": schedule,
    }


def calculate_retirement(
    *,
    current_age: int,
    retirement_age: int,
    current_savings: Decimal,
    monthly_contribution: Decimal,
    annual_return_percent: Decimal,
    annual_inflation_percent: Decimal = ZERO,
    desired_annual_income: Decimal = ZERO,
    safe_withdrawal_rate_percent: Decimal = Decimal("4.0000"),
) -> dict:
    years_to_retirement = retirement_age - current_age
    monthly_return = (annual_return_percent / HUNDRED) / TWELVE
    inflation_rate = annual_inflation_percent / HUNDRED
    swr = safe_withdrawal_rate_percent / HUNDRED

    balance = current_savings
    schedule: list[dict] = []

    for year in range(1, years_to_retirement + 1):
        for _ in range(12):
            balance = balance * (ONE + monthly_return) + monthly_contribution
        inflation_factor = (ONE + inflation_rate) ** year
        real_balance = balance / inflation_factor if inflation_factor > ZERO else balance
        schedule.append(
            {
                "year": year,
                "age": current_age + year,
                "nominal_balance": _q_money(balance),
                "real_balance": _q_money(real_balance),
            }
        )

    if years_to_retirement == 0:
        projected_real_balance = current_savings
    else:
        total_inflation_factor = (ONE + inflation_rate) ** years_to_retirement
        projected_real_balance = (
            balance / total_inflation_factor if total_inflation_factor > ZERO else balance
        )

    fire_target_number = desired_annual_income / swr if swr > ZERO else ZERO
    sustainable_annual_withdrawal = projected_real_balance * swr
    sustainable_monthly_withdrawal = sustainable_annual_withdrawal / TWELVE
    funding_gap = max(ZERO, fire_target_number - projected_real_balance)
    is_on_track = projected_real_balance >= fire_target_number

    return {
        "years_to_retirement": years_to_retirement,
        "projected_nominal_balance": _q_money(balance),
        "projected_real_balance": _q_money(projected_real_balance),
        "fire_target_number": _q_money(fire_target_number),
        "sustainable_annual_withdrawal": _q_money(sustainable_annual_withdrawal),
        "sustainable_monthly_withdrawal": _q_money(sustainable_monthly_withdrawal),
        "funding_gap": _q_money(funding_gap),
        "is_on_track": is_on_track,
        "schedule": schedule,
    }


def calculate_savings_goal(
    *,
    target_amount: Decimal,
    current_savings: Decimal = ZERO,
    annual_rate_percent: Decimal = ZERO,
    years: int = 1,
) -> dict:
    if years == 0:
        is_already_funded = current_savings >= target_amount
        shortfall = max(ZERO, target_amount - current_savings)
        return {
            "required_monthly_contribution": _q_money(shortfall),
            "total_contributions": _q_money(current_savings + shortfall),
            "total_interest_earned": _q_money(ZERO),
            "future_value_of_current_savings": _q_money(current_savings),
            "is_already_funded": is_already_funded,
        }

    months = years * 12
    monthly_rate = (annual_rate_percent / HUNDRED) / TWELVE
    factor = (ONE + monthly_rate) ** months
    fv_current = current_savings * factor

    if fv_current >= target_amount:
        return {
            "required_monthly_contribution": _q_money(ZERO),
            "total_contributions": _q_money(current_savings),
            "total_interest_earned": _q_money(fv_current - current_savings),
            "future_value_of_current_savings": _q_money(fv_current),
            "is_already_funded": True,
        }

    remaining_target = target_amount - fv_current
    if monthly_rate == ZERO:
        required_monthly = remaining_target / Decimal(months)
    else:
        annuity_factor = (factor - ONE) / monthly_rate
        required_monthly = remaining_target / annuity_factor

    total_contributions = current_savings + (required_monthly * Decimal(months))
    total_interest_earned = max(ZERO, target_amount - total_contributions)

    return {
        "required_monthly_contribution": _q_money(required_monthly),
        "total_contributions": _q_money(total_contributions),
        "total_interest_earned": _q_money(total_interest_earned),
        "future_value_of_current_savings": _q_money(fv_current),
        "is_already_funded": False,
    }


def calculate_emergency_fund(
    *,
    monthly_essential_expenses: Decimal,
    target_months: int = 6,
    current_emergency_savings: Decimal = ZERO,
    monthly_savings_capacity: Decimal = ZERO,
) -> dict:
    target_fund = monthly_essential_expenses * Decimal(target_months)
    amount_remaining = max(ZERO, target_fund - current_emergency_savings)
    coverage_months_current = current_emergency_savings / monthly_essential_expenses
    raw_progress = (
        (current_emergency_savings / target_fund) * HUNDRED if target_fund > ZERO else HUNDRED
    )
    funding_progress_percent = min(HUNDRED, raw_progress)

    if amount_remaining == ZERO:
        months_to_goal: Decimal | None = ZERO
    elif monthly_savings_capacity > ZERO:
        months_to_goal = amount_remaining / monthly_savings_capacity
    else:
        months_to_goal = None

    return {
        "target_fund": _q_money(target_fund),
        "amount_remaining": _q_money(amount_remaining),
        "coverage_months_current": _q_money(coverage_months_current),
        "months_to_goal": _q_money(months_to_goal) if months_to_goal is not None else None,
        "funding_progress_percent": _q_pct(funding_progress_percent),
    }


def calculate_currency_conversion(
    *,
    amount: Decimal,
    exchange_rate: Decimal,
    fee_percent: Decimal = ZERO,
    fixed_fee: Decimal = ZERO,
) -> dict:
    gross_converted = amount * exchange_rate
    percentage_fee_amount = amount * (fee_percent / HUNDRED)
    total_fee_in_source = percentage_fee_amount + fixed_fee
    net_source_amount = max(ZERO, amount - total_fee_in_source)
    net_converted_amount = net_source_amount * exchange_rate
    effective_exchange_rate = net_converted_amount / amount if amount > ZERO else ZERO

    return {
        "gross_converted_amount": _q_money(gross_converted),
        "percentage_fee_amount": _q_money(percentage_fee_amount),
        "fixed_fee_amount": _q_money(fixed_fee),
        "total_fee_in_source": _q_money(total_fee_in_source),
        "net_source_amount": _q_money(net_source_amount),
        "net_converted_amount": _q_money(net_converted_amount),
        "effective_exchange_rate": _q_unit(effective_exchange_rate),
    }


def calculate_break_even(
    *,
    fixed_costs: Decimal,
    variable_cost_per_unit: Decimal,
    price_per_unit: Decimal,
) -> dict:
    contribution_margin = price_per_unit - variable_cost_per_unit
    margin_ratio_percent = (contribution_margin / price_per_unit) * HUNDRED
    break_even_units = fixed_costs / contribution_margin
    break_even_revenue = break_even_units * price_per_unit

    return {
        "contribution_margin_per_unit": _q_money(contribution_margin),
        "contribution_margin_ratio_percent": _q_pct(margin_ratio_percent),
        "break_even_units": _q_unit(break_even_units),
        "break_even_revenue": _q_money(break_even_revenue),
    }


def calculate_position_size(
    *,
    account_balance: Decimal,
    risk_percent: Decimal,
    entry_price: Decimal,
    stop_loss_price: Decimal,
    target_price: Decimal | None = None,
) -> dict:
    risk_amount = account_balance * (risk_percent / HUNDRED)
    risk_per_unit = abs(entry_price - stop_loss_price)
    position_units = risk_amount / risk_per_unit
    position_value = position_units * entry_price
    position_percent_of_account = (position_value / account_balance) * HUNDRED

    potential_profit: Decimal | None = None
    risk_reward_ratio: Decimal | None = None
    if target_price is not None:
        reward_per_unit = abs(target_price - entry_price)
        potential_profit = _q_money(position_units * reward_per_unit)
        risk_reward_ratio = _q_pct(reward_per_unit / risk_per_unit)

    return {
        "risk_amount": _q_money(risk_amount),
        "risk_per_unit": _q_unit(risk_per_unit),
        "position_units": _q_unit(position_units),
        "position_value": _q_money(position_value),
        "position_percent_of_account": _q_pct(position_percent_of_account),
        "potential_profit": potential_profit,
        "risk_reward_ratio": risk_reward_ratio,
    }


def calculate_real_return(
    *,
    nominal_return_percent: Decimal,
    inflation_percent: Decimal,
    tax_rate_percent: Decimal = ZERO,
    initial_investment: Decimal = Decimal("10000.00"),
    years: int = 1,
) -> dict:
    nominal_rate = nominal_return_percent / HUNDRED
    inflation_rate = inflation_percent / HUNDRED
    tax_rate = tax_rate_percent / HUNDRED

    after_tax_nominal_rate = nominal_rate * (ONE - tax_rate)
    real_rate = ((ONE + after_tax_nominal_rate) / (ONE + inflation_rate)) - ONE

    if years == 0:
        nominal_final = initial_investment
        after_tax_final = initial_investment
        real_final = initial_investment
    else:
        nominal_final = initial_investment * ((ONE + nominal_rate) ** years)
        after_tax_final = initial_investment * ((ONE + after_tax_nominal_rate) ** years)
        inflation_factor = (ONE + inflation_rate) ** years
        real_final = after_tax_final / inflation_factor if inflation_factor > ZERO else after_tax_final

    return {
        "after_tax_nominal_return_percent": _q_pct(after_tax_nominal_rate * HUNDRED),
        "real_return_percent": _q_pct(real_rate * HUNDRED),
        "nominal_final_value": _q_money(nominal_final),
        "after_tax_final_value": _q_money(after_tax_final),
        "real_final_value": _q_money(real_final),
    }


@transaction.atomic
def create_saved_calculation(
    *,
    user,
    calculator_type: str,
    title: str,
    input_parameters: dict,
    result: dict,
) -> SavedCalculation:
    return SavedCalculation.objects.create(
        user=user,
        calculator_type=calculator_type,
        title=title,
        input_parameters=input_parameters,
        result=result,
    )


@transaction.atomic
def delete_saved_calculation(*, calculation: SavedCalculation) -> None:
    calculation.delete()
