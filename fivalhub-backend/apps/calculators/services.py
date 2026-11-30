from decimal import ROUND_HALF_UP, Decimal, localcontext

MONEY_QUANT = Decimal("0.01")
PCT_QUANT = Decimal("0.0001")
UNIT_QUANT = Decimal("0.00000001")
HUNDRED = Decimal("100")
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
