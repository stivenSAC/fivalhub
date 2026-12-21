"""Extended deterministic financial calculators (pure Decimal arithmetic, zero floats)."""

from decimal import Decimal, localcontext

from apps.calculators.services import (
    HUNDRED,
    ONE,
    TWELVE,
    ZERO,
    _decimal_pow,
    _q_money,
    _q_pct,
    _q_unit,
    calculate_loan_amortization,
)

TWO = Decimal("2")
THREE = Decimal("3")
DAYS_365 = Decimal("365")


def _ln(value: Decimal) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = 34
        return value.ln()


# ---------------------------------------------------------------------------
# 15. Rule of 72 & Exact Doubling Time
# ---------------------------------------------------------------------------
def calculate_rule_of_72(
    *,
    annual_rate_percent: Decimal,
    initial_amount: Decimal = Decimal("10000.00"),
) -> dict:
    rate = annual_rate_percent / HUNDRED
    rule_72_years = Decimal("72") / annual_rate_percent
    exact_years = _ln(TWO) / _ln(ONE + rate)
    triple_years = _ln(THREE) / _ln(ONE + rate)
    diff_years = abs(rule_72_years - exact_years)

    return {
        "rule_of_72_years": _q_money(rule_72_years),
        "exact_doubling_years": _q_money(exact_years),
        "tripling_years": _q_money(triple_years),
        "approximation_difference_years": _q_pct(diff_years),
        "doubled_amount": _q_money(initial_amount * TWO),
    }


# ---------------------------------------------------------------------------
# 16. CD / Fixed Deposit (CDT)
# ---------------------------------------------------------------------------
def calculate_cd_fixed_deposit(
    *,
    principal: Decimal,
    annual_effective_rate_percent: Decimal,
    term_days: int,
    withholding_tax_percent: Decimal = Decimal("4.0000"),
    day_count_basis: int = 365,
) -> dict:
    ea_rate = annual_effective_rate_percent / HUNDRED
    basis = Decimal(day_count_basis)
    exponent = Decimal(term_days) / basis
    gross_final = principal * _decimal_pow(ONE + ea_rate, exponent)
    gross_interest = gross_final - principal
    tax_amount = gross_interest * (withholding_tax_percent / HUNDRED)
    net_interest = gross_interest - tax_amount
    net_final = principal + net_interest
    net_effective_rate = (
        (_decimal_pow(net_final / principal, basis / Decimal(term_days)) - ONE) * HUNDRED
        if term_days > 0 and principal > ZERO
        else ZERO
    )

    return {
        "gross_interest": _q_money(gross_interest),
        "tax_withheld": _q_money(tax_amount),
        "net_interest": _q_money(net_interest),
        "final_net_amount": _q_money(net_final),
        "net_effective_annual_rate_percent": _q_pct(net_effective_rate),
    }


# ---------------------------------------------------------------------------
# 17. Portfolio Rebalancing
# ---------------------------------------------------------------------------
def calculate_portfolio_rebalance(
    *,
    holdings: list[dict],
    new_contribution: Decimal = ZERO,
) -> dict:
    current_total = sum((h["current_value"] for h in holdings), ZERO)
    target_total = current_total + new_contribution
    actions: list[dict] = []
    total_buys = ZERO
    total_sells = ZERO

    for h in holdings:
        target_val = target_total * (h["target_percent"] / HUNDRED)
        delta = target_val - h["current_value"]
        current_pct = (h["current_value"] / current_total * HUNDRED) if current_total > ZERO else ZERO
        action = "BUY" if delta > Decimal("0.005") else ("SELL" if delta < Decimal("-0.005") else "HOLD")
        if delta > ZERO:
            total_buys += delta
        elif delta < ZERO:
            total_sells += abs(delta)
        actions.append(
            {
                "name": h["name"],
                "current_value": _q_money(h["current_value"]),
                "current_percent": _q_pct(current_pct),
                "target_percent": _q_pct(h["target_percent"]),
                "target_value": _q_money(target_val),
                "trade_amount": _q_money(delta),
                "action": action,
            }
        )

    return {
        "current_total_value": _q_money(current_total),
        "new_total_value": _q_money(target_total),
        "total_to_buy": _q_money(total_buys),
        "total_to_sell": _q_money(total_sells),
        "actions": actions,
    }


# ---------------------------------------------------------------------------
# 18. Credit Card Payoff
# ---------------------------------------------------------------------------
def calculate_credit_card_payoff(
    *,
    balance: Decimal,
    annual_rate_percent: Decimal,
    monthly_payment: Decimal,
) -> dict:
    monthly_rate = (annual_rate_percent / HUNDRED) / TWELVE
    first_month_interest = balance * monthly_rate

    if monthly_payment <= first_month_interest and monthly_rate > ZERO:
        min_required = first_month_interest + Decimal("1.00")
        return {
            "can_pay_off": False,
            "months_to_payoff": 0,
            "years_to_payoff": _q_money(ZERO),
            "total_paid": _q_money(ZERO),
            "total_interest": _q_money(ZERO),
            "minimum_payment_to_reduce_balance": _q_money(min_required),
            "schedule": [],
        }

    remaining = balance
    total_paid = ZERO
    total_interest = ZERO
    months = 0
    schedule: list[dict] = []
    max_months = 600

    while remaining > ZERO and months < max_months:
        months += 1
        interest = remaining * monthly_rate
        principal_paid = monthly_payment - interest
        if principal_paid >= remaining:
            principal_paid = remaining
            payment = principal_paid + interest
            remaining = ZERO
        else:
            payment = monthly_payment
            remaining -= principal_paid

        total_paid += payment
        total_interest += interest
        if months <= 120 or remaining == ZERO:
            schedule.append(
                {
                    "month": months,
                    "payment": _q_money(payment),
                    "principal": _q_money(principal_paid),
                    "interest": _q_money(interest),
                    "remaining_balance": _q_money(remaining),
                }
            )

    return {
        "can_pay_off": remaining == ZERO,
        "months_to_payoff": months,
        "years_to_payoff": _q_money(Decimal(months) / TWELVE),
        "total_paid": _q_money(total_paid),
        "total_interest": _q_money(total_interest),
        "minimum_payment_to_reduce_balance": _q_money(first_month_interest + Decimal("1.00")),
        "schedule": schedule,
    }


# ---------------------------------------------------------------------------
# 19. Auto Loan
# ---------------------------------------------------------------------------
def calculate_auto_loan(
    *,
    vehicle_price: Decimal,
    down_payment: Decimal = ZERO,
    trade_in_value: Decimal = ZERO,
    sales_tax_percent: Decimal = ZERO,
    annual_rate_percent: Decimal = Decimal("8.50"),
    term_months: int = 60,
) -> dict:
    taxable_amount = max(ZERO, vehicle_price - trade_in_value)
    sales_tax_amount = taxable_amount * (sales_tax_percent / HUNDRED)
    loan_amount = max(ZERO, vehicle_price + sales_tax_amount - down_payment - trade_in_value)

    if loan_amount == ZERO:
        return {
            "loan_amount": _q_money(ZERO),
            "sales_tax_amount": _q_money(sales_tax_amount),
            "monthly_payment": _q_money(ZERO),
            "total_interest": _q_money(ZERO),
            "total_loan_payments": _q_money(ZERO),
            "total_vehicle_cost": _q_money(vehicle_price + sales_tax_amount),
        }

    amort = calculate_loan_amortization(
        principal=loan_amount,
        annual_rate_percent=annual_rate_percent,
        term_months=term_months,
    )
    total_vehicle_cost = down_payment + trade_in_value + amort["total_payment"]
    return {
        "loan_amount": _q_money(loan_amount),
        "sales_tax_amount": _q_money(sales_tax_amount),
        "monthly_payment": amort["monthly_payment"],
        "total_interest": amort["total_interest"],
        "total_loan_payments": amort["total_payment"],
        "total_vehicle_cost": _q_money(total_vehicle_cost),
    }


# ---------------------------------------------------------------------------
# 20. Debt Payoff (Avalanche vs. Snowball)
# ---------------------------------------------------------------------------
def _simulate_debt_strategy(debts: list[dict], extra_monthly: Decimal, strategy: str) -> tuple[int, Decimal, Decimal]:
    state = [
        {
            "name": d["name"],
            "balance": Decimal(d["balance"]),
            "rate": (Decimal(d["annual_rate_percent"]) / HUNDRED) / TWELVE,
            "min_payment": Decimal(d["min_payment"]),
        }
        for d in debts
        if Decimal(d["balance"]) > ZERO
    ]
    if not state:
        return 0, ZERO, ZERO

    total_interest = ZERO
    total_paid = ZERO
    months = 0
    max_months = 600

    while any(item["balance"] > ZERO for item in state) and months < max_months:
        months += 1
        active = [item for item in state if item["balance"] > ZERO]
        if strategy == "avalanche":
            active.sort(key=lambda x: (-x["rate"], x["balance"]))
        else:
            active.sort(key=lambda x: (x["balance"], -x["rate"]))

        # Accrue interest and apply minimum payments
        available_extra = extra_monthly
        for item in active:
            interest = item["balance"] * item["rate"]
            item["balance"] += interest
            total_interest += interest

        for item in active:
            pay = min(item["balance"], item["min_payment"])
            item["balance"] -= pay
            total_paid += pay
            if pay < item["min_payment"]:
                available_extra += item["min_payment"] - pay

        # Apply freed + extra budget to target debt(s)
        for item in active:
            if available_extra <= ZERO:
                break
            if item["balance"] <= ZERO:
                continue
            extra_pay = min(item["balance"], available_extra)
            item["balance"] -= extra_pay
            total_paid += extra_pay
            available_extra -= extra_pay

    return months, total_interest, total_paid


def calculate_debt_payoff(
    *,
    debts: list[dict],
    extra_monthly_payment: Decimal = ZERO,
) -> dict:
    av_months, av_interest, av_total = _simulate_debt_strategy(debts, extra_monthly_payment, "avalanche")
    sb_months, sb_interest, sb_total = _simulate_debt_strategy(debts, extra_monthly_payment, "snowball")
    interest_saved = max(ZERO, sb_interest - av_interest)
    months_saved = max(0, sb_months - av_months)
    total_debt = sum((Decimal(d["balance"]) for d in debts), ZERO)

    return {
        "total_initial_debt": _q_money(total_debt),
        "avalanche_months": av_months,
        "avalanche_total_interest": _q_money(av_interest),
        "avalanche_total_paid": _q_money(av_total),
        "snowball_months": sb_months,
        "snowball_total_interest": _q_money(sb_interest),
        "snowball_total_paid": _q_money(sb_total),
        "interest_saved_with_avalanche": _q_money(interest_saved),
        "months_saved_with_avalanche": months_saved,
    }


# ---------------------------------------------------------------------------
# 21. Effective Annual Rate (EAR / EA) <-> Nominal / Periodic Converter
# ---------------------------------------------------------------------------
def calculate_ear_apr_converter(
    *,
    input_rate_percent: Decimal,
    rate_type: str = "nominal_annual",
    compounding_per_year: int = 12,
) -> dict:
    rate = input_rate_percent / HUNDRED
    n = Decimal(compounding_per_year)

    if rate_type == "effective_annual":
        ear = rate
        periodic = _decimal_pow(ONE + ear, ONE / n) - ONE
        nominal_annual = periodic * n
    elif rate_type == "periodic":
        periodic = rate
        nominal_annual = periodic * n
        ear = _decimal_pow(ONE + periodic, n) - ONE
    else:
        # nominal_annual (APR)
        nominal_annual = rate
        periodic = nominal_annual / n
        ear = _decimal_pow(ONE + periodic, n) - ONE

    monthly_effective = _decimal_pow(ONE + ear, ONE / TWELVE) - ONE
    daily_effective = _decimal_pow(ONE + ear, ONE / DAYS_365) - ONE

    return {
        "effective_annual_rate_percent": _q_pct(ear * HUNDRED),
        "nominal_annual_rate_percent": _q_pct(nominal_annual * HUNDRED),
        "periodic_rate_percent": _q_pct(periodic * HUNDRED),
        "monthly_effective_rate_percent": _q_pct(monthly_effective * HUNDRED),
        "daily_effective_rate_percent": _q_pct(daily_effective * HUNDRED),
    }


# ---------------------------------------------------------------------------
# 22. Loan Comparison (Offer A vs Offer B)
# ---------------------------------------------------------------------------
def calculate_loan_comparison(
    *,
    principal: Decimal,
    rate_a_percent: Decimal,
    term_months_a: int,
    fee_a: Decimal = ZERO,
    rate_b_percent: Decimal,
    term_months_b: int,
    fee_b: Decimal = ZERO,
) -> dict:
    loan_a = calculate_loan_amortization(
        principal=principal,
        annual_rate_percent=rate_a_percent,
        term_months=term_months_a,
    )
    loan_b = calculate_loan_amortization(
        principal=principal,
        annual_rate_percent=rate_b_percent,
        term_months=term_months_b,
    )
    total_cost_a = loan_a["total_payment"] + fee_a
    total_cost_b = loan_b["total_payment"] + fee_b
    savings = abs(total_cost_a - total_cost_b)
    recommended = "A" if total_cost_a <= total_cost_b else "B"

    return {
        "monthly_payment_a": loan_a["monthly_payment"],
        "total_interest_a": loan_a["total_interest"],
        "total_cost_a": _q_money(total_cost_a),
        "monthly_payment_b": loan_b["monthly_payment"],
        "total_interest_b": loan_b["total_interest"],
        "total_cost_b": _q_money(total_cost_b),
        "monthly_difference": _q_money(abs(loan_a["monthly_payment"] - loan_b["monthly_payment"])),
        "total_savings": _q_money(savings),
        "recommended_option": recommended,
    }


# ---------------------------------------------------------------------------
# 23. Rental Property Yield, Cap Rate & Cash-on-Cash
# ---------------------------------------------------------------------------
def calculate_rental_yield(
    *,
    property_price: Decimal,
    down_payment: Decimal,
    closing_costs: Decimal = ZERO,
    monthly_rent: Decimal,
    vacancy_rate_percent: Decimal = Decimal("5.00"),
    annual_operating_expenses: Decimal = ZERO,
    monthly_mortgage_payment: Decimal = ZERO,
) -> dict:
    gross_annual_rent = monthly_rent * TWELVE
    effective_annual_rent = gross_annual_rent * (ONE - (vacancy_rate_percent / HUNDRED))
    noi = effective_annual_rent - annual_operating_expenses
    annual_debt_service = monthly_mortgage_payment * TWELVE
    annual_cash_flow = noi - annual_debt_service
    monthly_cash_flow = annual_cash_flow / TWELVE

    gross_yield = (gross_annual_rent / property_price) * HUNDRED
    cap_rate = (noi / property_price) * HUNDRED
    total_cash_invested = down_payment + closing_costs
    cash_on_cash = (
        (annual_cash_flow / total_cash_invested) * HUNDRED
        if total_cash_invested > ZERO
        else cap_rate
    )

    return {
        "gross_annual_rent": _q_money(gross_annual_rent),
        "net_operating_income": _q_money(noi),
        "monthly_cash_flow": _q_money(monthly_cash_flow),
        "annual_cash_flow": _q_money(annual_cash_flow),
        "gross_rental_yield_percent": _q_pct(gross_yield),
        "cap_rate_percent": _q_pct(cap_rate),
        "cash_on_cash_return_percent": _q_pct(cash_on_cash),
    }


# ---------------------------------------------------------------------------
# 24. Rent vs. Buy Home
# ---------------------------------------------------------------------------
def calculate_rent_vs_buy(
    *,
    home_price: Decimal,
    down_payment_percent: Decimal = Decimal("20.00"),
    mortgage_rate_percent: Decimal = Decimal("6.50"),
    mortgage_term_years: int = 30,
    annual_home_appreciation_percent: Decimal = Decimal("3.50"),
    annual_ownership_cost_percent: Decimal = Decimal("1.50"),
    monthly_rent: Decimal = Decimal("1800.00"),
    annual_rent_increase_percent: Decimal = Decimal("3.00"),
    investment_return_percent: Decimal = Decimal("7.00"),
    horizon_years: int = 10,
) -> dict:
    down_payment = home_price * (down_payment_percent / HUNDRED)
    closing_buy = home_price * Decimal("0.03")
    loan_principal = home_price - down_payment
    monthly_mort_rate = (mortgage_rate_percent / HUNDRED) / TWELVE
    total_mort_months = mortgage_term_years * 12

    if loan_principal == ZERO:
        monthly_pi = ZERO
    elif monthly_mort_rate == ZERO:
        monthly_pi = loan_principal / Decimal(total_mort_months)
    else:
        f = (ONE + monthly_mort_rate) ** total_mort_months
        monthly_pi = loan_principal * (monthly_mort_rate * f) / (f - ONE)

    # Track buying vs renting invested portfolio year by year
    home_val = home_price
    loan_bal = loan_principal
    rent_curr = monthly_rent
    renter_portfolio = down_payment + closing_buy
    monthly_inv_rate = (investment_return_percent / HUNDRED) / TWELVE
    total_buy_outflow = down_payment + closing_buy
    total_rent_outflow = ZERO
    break_even_year: int | None = None
    schedule: list[dict] = []

    for year in range(1, horizon_years + 1):
        yearly_maint = home_val * (annual_ownership_cost_percent / HUNDRED)
        monthly_maint = yearly_maint / TWELVE
        for _ in range(12):
            if loan_bal > ZERO:
                interest = loan_bal * monthly_mort_rate
                princ = min(loan_bal, monthly_pi - interest)
                pi_paid = princ + interest
                loan_bal -= princ
            else:
                pi_paid = ZERO

            buy_monthly = pi_paid + monthly_maint
            total_buy_outflow += buy_monthly
            total_rent_outflow += rent_curr

            # Difference invested (if renting is cheaper, renter invests savings; if buying is cheaper, subtracts)
            monthly_diff = buy_monthly - rent_curr
            renter_portfolio = renter_portfolio * (ONE + monthly_inv_rate) + monthly_diff

        home_val = home_val * (ONE + (annual_home_appreciation_percent / HUNDRED))
        selling_costs = home_val * Decimal("0.06")
        buyer_net_worth = home_val - selling_costs - loan_bal
        if break_even_year is None and buyer_net_worth >= renter_portfolio:
            break_even_year = year

        schedule.append(
            {
                "year": year,
                "buyer_net_worth": _q_money(buyer_net_worth),
                "renter_net_worth": _q_money(renter_portfolio),
                "home_value": _q_money(home_val),
            }
        )
        rent_curr = rent_curr * (ONE + (annual_rent_increase_percent / HUNDRED))

    final_buyer = schedule[-1]["buyer_net_worth"] if schedule else ZERO
    final_renter = schedule[-1]["renter_net_worth"] if schedule else ZERO
    winner = "BUY" if final_buyer >= final_renter else "RENT"

    return {
        "buyer_net_worth": _q_money(final_buyer),
        "renter_net_worth": _q_money(final_renter),
        "net_advantage": _q_money(abs(final_buyer - final_renter)),
        "recommended_choice": winner,
        "break_even_year": break_even_year,
        "total_buy_outflow": _q_money(total_buy_outflow),
        "total_rent_outflow": _q_money(total_rent_outflow),
        "schedule": schedule,
    }


# ---------------------------------------------------------------------------
# 25. Mortgage Refinance Break-Even
# ---------------------------------------------------------------------------
def calculate_mortgage_refinance(
    *,
    remaining_balance: Decimal,
    current_rate_percent: Decimal,
    remaining_months: int,
    new_rate_percent: Decimal,
    new_term_months: int,
    closing_costs: Decimal = ZERO,
) -> dict:
    curr = calculate_loan_amortization(
        principal=remaining_balance,
        annual_rate_percent=current_rate_percent,
        term_months=remaining_months,
    )
    refi = calculate_loan_amortization(
        principal=remaining_balance,
        annual_rate_percent=new_rate_percent,
        term_months=new_term_months,
    )
    monthly_savings = curr["monthly_payment"] - refi["monthly_payment"]
    lifetime_net_savings = curr["total_payment"] - (refi["total_payment"] + closing_costs)

    if monthly_savings > ZERO and closing_costs > ZERO:
        break_even_months: Decimal | None = _q_money(closing_costs / monthly_savings)
    elif monthly_savings > ZERO and closing_costs == ZERO:
        break_even_months = _q_money(ZERO)
    else:
        break_even_months = None

    return {
        "current_monthly_payment": curr["monthly_payment"],
        "new_monthly_payment": refi["monthly_payment"],
        "monthly_savings": _q_money(monthly_savings),
        "break_even_months": break_even_months,
        "lifetime_interest_savings": _q_money(curr["total_interest"] - refi["total_interest"]),
        "lifetime_net_savings": _q_money(lifetime_net_savings),
        "is_worth_refinancing": lifetime_net_savings > ZERO,
    }


# ---------------------------------------------------------------------------
# 26. 50/30/20 Budget
# ---------------------------------------------------------------------------
def calculate_budget_50_30_20(
    *,
    monthly_net_income: Decimal,
    needs_percent: Decimal = Decimal("50.00"),
    wants_percent: Decimal = Decimal("30.00"),
    savings_percent: Decimal = Decimal("20.00"),
) -> dict:
    needs_m = monthly_net_income * (needs_percent / HUNDRED)
    wants_m = monthly_net_income * (wants_percent / HUNDRED)
    savings_m = monthly_net_income * (savings_percent / HUNDRED)

    return {
        "monthly_needs": _q_money(needs_m),
        "monthly_wants": _q_money(wants_m),
        "monthly_savings": _q_money(savings_m),
        "annual_needs": _q_money(needs_m * TWELVE),
        "annual_wants": _q_money(wants_m * TWELVE),
        "annual_savings": _q_money(savings_m * TWELVE),
    }


# ---------------------------------------------------------------------------
# 27. Net Worth
# ---------------------------------------------------------------------------
def calculate_net_worth(
    *,
    cash_and_savings: Decimal = ZERO,
    investments: Decimal = ZERO,
    crypto: Decimal = ZERO,
    real_estate: Decimal = ZERO,
    other_assets: Decimal = ZERO,
    mortgage_debt: Decimal = ZERO,
    credit_card_debt: Decimal = ZERO,
    other_loans: Decimal = ZERO,
) -> dict:
    total_assets = cash_and_savings + investments + crypto + real_estate + other_assets
    total_liabilities = mortgage_debt + credit_card_debt + other_loans
    net_worth = total_assets - total_liabilities
    liquid_net_worth = (cash_and_savings + investments + crypto) - (credit_card_debt + other_loans)
    debt_to_asset = (total_liabilities / total_assets) * HUNDRED if total_assets > ZERO else ZERO

    return {
        "total_assets": _q_money(total_assets),
        "total_liabilities": _q_money(total_liabilities),
        "net_worth": _q_money(net_worth),
        "liquid_net_worth": _q_money(liquid_net_worth),
        "debt_to_asset_ratio_percent": _q_pct(debt_to_asset),
    }


# ---------------------------------------------------------------------------
# 28. FIRE Number & Years to Financial Independence
# ---------------------------------------------------------------------------
def calculate_fire_number(
    *,
    annual_expenses: Decimal,
    current_portfolio: Decimal = ZERO,
    annual_savings: Decimal = ZERO,
    expected_real_return_percent: Decimal = Decimal("5.00"),
    safe_withdrawal_rate_percent: Decimal = Decimal("4.00"),
) -> dict:
    swr = safe_withdrawal_rate_percent / HUNDRED
    fire_target = annual_expenses / swr
    lean_fire = (annual_expenses * Decimal("0.75")) / swr
    fat_fire = (annual_expenses * Decimal("1.50")) / swr
    progress = min(HUNDRED, (current_portfolio / fire_target) * HUNDRED) if fire_target > ZERO else HUNDRED

    real_r = expected_real_return_percent / HUNDRED
    balance = current_portfolio
    years_to_fire: int | None = 0 if balance >= fire_target else None
    schedule: list[dict] = []

    for year in range(1, 61):
        balance = balance * (ONE + real_r) + annual_savings
        schedule.append(
            {
                "year": year,
                "portfolio_value": _q_money(balance),
                "fire_target": _q_money(fire_target),
            }
        )
        if years_to_fire is None and balance >= fire_target:
            years_to_fire = year
        if years_to_fire is not None and year >= min(60, years_to_fire + 5):
            break

    return {
        "fire_number": _q_money(fire_target),
        "lean_fire_number": _q_money(lean_fire),
        "fat_fire_number": _q_money(fat_fire),
        "current_progress_percent": _q_pct(progress),
        "years_to_fire": years_to_fire,
        "schedule": schedule,
    }


# ---------------------------------------------------------------------------
# 29. Crypto Profit & Fee
# ---------------------------------------------------------------------------
def calculate_crypto_profit(
    *,
    investment_amount: Decimal,
    buy_price: Decimal,
    sell_price: Decimal,
    buy_fee_percent: Decimal = Decimal("0.10"),
    sell_fee_percent: Decimal = Decimal("0.10"),
    tax_rate_percent: Decimal = ZERO,
) -> dict:
    buy_fee = investment_amount * (buy_fee_percent / HUNDRED)
    net_invested = investment_amount - buy_fee
    coins_acquired = net_invested / buy_price
    gross_exit = coins_acquired * sell_price
    sell_fee = gross_exit * (sell_fee_percent / HUNDRED)
    net_exit_before_tax = gross_exit - sell_fee
    pre_tax_profit = net_exit_before_tax - investment_amount
    tax_amount = max(ZERO, pre_tax_profit) * (tax_rate_percent / HUNDRED)
    net_profit = pre_tax_profit - tax_amount
    roi_pct = (net_profit / investment_amount) * HUNDRED if investment_amount > ZERO else ZERO
    fee_factor = (ONE - buy_fee_percent / HUNDRED) * (ONE - sell_fee_percent / HUNDRED)
    break_even_price = buy_price / fee_factor if fee_factor > ZERO else buy_price

    return {
        "coins_acquired": _q_unit(coins_acquired),
        "total_fees": _q_money(buy_fee + sell_fee),
        "gross_exit_value": _q_money(gross_exit),
        "tax_amount": _q_money(tax_amount),
        "net_profit": _q_money(net_profit),
        "net_roi_percent": _q_pct(roi_pct),
        "break_even_sell_price": _q_unit(break_even_price),
    }


# ---------------------------------------------------------------------------
# 30. Stock Average Cost
# ---------------------------------------------------------------------------
def calculate_stock_average_price(
    *,
    lots: list[dict],
    current_price: Decimal | None = None,
) -> dict:
    total_shares = sum((Decimal(lot["shares"]) for lot in lots), ZERO)
    total_cost = sum((Decimal(lot["shares"]) * Decimal(lot["price"]) for lot in lots), ZERO)
    avg_price = total_cost / total_shares if total_shares > ZERO else ZERO

    current_value: Decimal | None = None
    unrealized_pnl: Decimal | None = None
    unrealized_pnl_pct: Decimal | None = None
    if current_price is not None:
        current_value = _q_money(total_shares * current_price)
        pnl = (total_shares * current_price) - total_cost
        unrealized_pnl = _q_money(pnl)
        unrealized_pnl_pct = _q_pct((pnl / total_cost) * HUNDRED) if total_cost > ZERO else _q_pct(ZERO)

    return {
        "total_shares": _q_unit(total_shares),
        "total_cost": _q_money(total_cost),
        "average_price": _q_unit(avg_price),
        "current_value": current_value,
        "unrealized_pnl": unrealized_pnl,
        "unrealized_pnl_percent": unrealized_pnl_pct,
    }


# ---------------------------------------------------------------------------
# 31. Trading Expectancy & Kelly Criterion
# ---------------------------------------------------------------------------
def calculate_risk_of_ruin(
    *,
    win_rate_percent: Decimal,
    average_win_amount: Decimal,
    average_loss_amount: Decimal,
    risk_per_trade_percent: Decimal = Decimal("1.00"),
) -> dict:
    p = win_rate_percent / HUNDRED
    q = ONE - p
    reward_risk_ratio = average_win_amount / average_loss_amount
    expectancy_money = (p * average_win_amount) - (q * average_loss_amount)
    expectancy_r = (p * reward_risk_ratio) - q
    profit_factor = (
        (p * average_win_amount) / (q * average_loss_amount)
        if q > ZERO
        else Decimal("999.9999")
    )
    kelly_raw = (p - (q / reward_risk_ratio)) * HUNDRED
    kelly_pct = max(ZERO, kelly_raw)
    half_kelly = kelly_pct / TWO

    # Classic simplified risk-of-ruin indicator (0% if negative edge -> 100%)
    if expectancy_r <= ZERO:
        edge_status = "NEGATIVE_EDGE"
    elif risk_per_trade_percent > kelly_pct:
        edge_status = "OVER_LEVERAGED"
    else:
        edge_status = "POSITIVE_EDGE"

    return {
        "reward_to_risk_ratio": _q_pct(reward_risk_ratio),
        "expectancy_per_trade": _q_money(expectancy_money),
        "expectancy_in_r": _q_pct(expectancy_r),
        "profit_factor": _q_pct(profit_factor),
        "full_kelly_percent": _q_pct(kelly_pct),
        "half_kelly_percent": _q_pct(half_kelly),
        "edge_status": edge_status,
    }


# ---------------------------------------------------------------------------
# 32. Profit Margin & Markup
# ---------------------------------------------------------------------------
def calculate_profit_margin(
    *,
    cost: Decimal,
    revenue: Decimal,
    operating_expenses: Decimal = ZERO,
    tax_rate_percent: Decimal = ZERO,
) -> dict:
    gross_profit = revenue - cost
    gross_margin_pct = (gross_profit / revenue) * HUNDRED
    markup_pct = (gross_profit / cost) * HUNDRED if cost > ZERO else ZERO
    ebt = gross_profit - operating_expenses
    taxes = max(ZERO, ebt) * (tax_rate_percent / HUNDRED)
    net_profit = ebt - taxes
    net_margin_pct = (net_profit / revenue) * HUNDRED

    return {
        "gross_profit": _q_money(gross_profit),
        "gross_margin_percent": _q_pct(gross_margin_pct),
        "markup_percent": _q_pct(markup_pct),
        "net_profit": _q_money(net_profit),
        "net_margin_percent": _q_pct(net_margin_pct),
    }


# ---------------------------------------------------------------------------
# 33. VAT / Sales Tax (IVA)
# ---------------------------------------------------------------------------
def calculate_vat_tax(
    *,
    amount: Decimal,
    tax_rate_percent: Decimal = Decimal("19.00"),
    mode: str = "add",
) -> dict:
    rate = tax_rate_percent / HUNDRED
    if mode == "remove":
        net_amount = amount / (ONE + rate)
        tax_amount = amount - net_amount
        gross_amount = amount
    else:
        net_amount = amount
        tax_amount = amount * rate
        gross_amount = amount + tax_amount

    return {
        "net_amount": _q_money(net_amount),
        "tax_amount": _q_money(tax_amount),
        "gross_amount": _q_money(gross_amount),
        "effective_tax_rate_percent": _q_pct(tax_rate_percent),
    }


# ---------------------------------------------------------------------------
# 34. Capital Gains Tax
# ---------------------------------------------------------------------------
def calculate_capital_gains_tax(
    *,
    buy_price: Decimal,
    sell_price: Decimal,
    quantity: Decimal,
    fees: Decimal = ZERO,
    tax_rate_percent: Decimal = Decimal("15.00"),
) -> dict:
    total_cost = (buy_price * quantity) + fees
    gross_proceeds = sell_price * quantity
    taxable_gain = gross_proceeds - total_cost
    tax_owed = max(ZERO, taxable_gain) * (tax_rate_percent / HUNDRED)
    net_profit = taxable_gain - tax_owed
    after_tax_roi = (net_profit / total_cost) * HUNDRED if total_cost > ZERO else ZERO

    return {
        "total_cost_basis": _q_money(total_cost),
        "gross_proceeds": _q_money(gross_proceeds),
        "taxable_gain": _q_money(taxable_gain),
        "tax_owed": _q_money(tax_owed),
        "net_after_tax_profit": _q_money(net_profit),
        "after_tax_roi_percent": _q_pct(after_tax_roi),
    }


# ---------------------------------------------------------------------------
# 35. Salary & Hourly Rate Converter
# ---------------------------------------------------------------------------
def calculate_hourly_salary(
    *,
    amount: Decimal,
    period: str = "monthly",
    hours_per_week: Decimal = Decimal("40"),
    weeks_per_year: Decimal = Decimal("52"),
    deductions_percent: Decimal = Decimal("15.00"),
) -> dict:
    annual_hours = hours_per_week * weeks_per_year
    if period == "hourly":
        annual_gross = amount * annual_hours
    elif period == "annual":
        annual_gross = amount
    elif period == "weekly":
        annual_gross = amount * weeks_per_year
    else:
        # monthly
        annual_gross = amount * TWELVE

    deduction_factor = ONE - (deductions_percent / HUNDRED)
    annual_net = annual_gross * deduction_factor

    hourly_gross = annual_gross / annual_hours if annual_hours > ZERO else ZERO
    monthly_gross = annual_gross / TWELVE
    biweekly_gross = annual_gross / Decimal("26")
    hourly_net = annual_net / annual_hours if annual_hours > ZERO else ZERO
    monthly_net = annual_net / TWELVE

    return {
        "gross_hourly": _q_money(hourly_gross),
        "gross_monthly": _q_money(monthly_gross),
        "gross_biweekly": _q_money(biweekly_gross),
        "gross_annual": _q_money(annual_gross),
        "net_hourly": _q_money(hourly_net),
        "net_monthly": _q_money(monthly_net),
        "net_annual": _q_money(annual_net),
    }
