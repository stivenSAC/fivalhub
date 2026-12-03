from datetime import date, datetime, time
from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.utils import timezone

from apps.personal_finance.models import (
    Budget,
    FinanceCategory,
    FinancialAccount,
    PersonalTransaction,
    SavingsGoal,
)
from apps.portfolios.services import resolve_fx_rate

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


def _fx_or_one(from_currency: str, to_currency: str) -> Decimal:
    rate = resolve_fx_rate(from_currency=from_currency, to_currency=to_currency)
    return rate if rate is not None else ONE


def calculate_account_balance(*, account: FinancialAccount) -> Decimal:
    balance = account.initial_balance
    outgoing = PersonalTransaction.objects.filter(owner=account.owner, account=account)
    for tx in outgoing:
        if tx.transaction_type == PersonalTransaction.TransactionType.INCOME:
            balance += tx.amount
        elif tx.transaction_type in {
            PersonalTransaction.TransactionType.EXPENSE,
            PersonalTransaction.TransactionType.TRANSFER,
        }:
            balance -= tx.amount

    incoming_transfers = PersonalTransaction.objects.filter(
        owner=account.owner,
        transaction_type=PersonalTransaction.TransactionType.TRANSFER,
        destination_account=account,
    )
    for tx in incoming_transfers:
        balance += tx.amount * tx.exchange_rate

    return _q_money(balance)


@transaction.atomic
def create_account(
    *,
    owner,
    name: str,
    account_type: str,
    currency: str = "USD",
    initial_balance: Decimal = ZERO,
) -> FinancialAccount:
    return FinancialAccount.objects.create(
        owner=owner,
        name=name,
        account_type=account_type,
        currency=currency.upper(),
        initial_balance=_q_money(initial_balance),
    )


@transaction.atomic
def update_account(
    *,
    account: FinancialAccount,
    name: str | None = None,
    initial_balance: Decimal | None = None,
) -> FinancialAccount:
    locked = FinancialAccount.objects.select_for_update().get(pk=account.pk)
    if name is not None:
        locked.name = name
    if initial_balance is not None:
        locked.initial_balance = _q_money(initial_balance)
    locked.save()
    return locked


@transaction.atomic
def soft_delete_account(*, account: FinancialAccount) -> None:
    locked = FinancialAccount.objects.select_for_update().get(pk=account.pk)
    locked.is_active = False
    locked.save(update_fields=["is_active", "updated_at"])


@transaction.atomic
def create_category(
    *,
    owner,
    name_es: str,
    name_en: str,
    category_type: str,
    icon: str = "",
    color: str = "#0F766E",
) -> FinanceCategory:
    return FinanceCategory.objects.create(
        owner=owner,
        name_es=name_es,
        name_en=name_en,
        category_type=category_type,
        icon=icon,
        color=color,
    )


@transaction.atomic
def create_transaction(
    *,
    owner,
    transaction_type: str,
    account: FinancialAccount,
    amount: Decimal,
    transaction_date: datetime,
    destination_account: FinancialAccount | None = None,
    category: FinanceCategory | None = None,
    exchange_rate: Decimal | None = None,
    description: str = "",
) -> PersonalTransaction:
    # Lock source account (and destination if transfer) to avoid concurrent anomalies
    FinancialAccount.objects.select_for_update().get(pk=account.pk)
    if destination_account is not None:
        FinancialAccount.objects.select_for_update().get(pk=destination_account.pk)

    fx = ONE
    if (
        transaction_type == PersonalTransaction.TransactionType.TRANSFER
        and destination_account is not None
    ):
        if exchange_rate is not None:
            fx = _q_unit(exchange_rate)
        elif account.currency != destination_account.currency:
            fx = _fx_or_one(account.currency, destination_account.currency)

    return PersonalTransaction.objects.create(
        owner=owner,
        transaction_type=transaction_type,
        account=account,
        destination_account=destination_account,
        category=category,
        amount=_q_money(amount),
        currency=account.currency,
        exchange_rate=fx,
        description=description,
        transaction_date=transaction_date,
    )


@transaction.atomic
def delete_transaction(*, tx: PersonalTransaction) -> None:
    tx.delete()


@transaction.atomic
def create_budget(
    *,
    owner,
    category: FinanceCategory,
    amount: Decimal,
    currency: str,
    period: str,
    start_date: date,
    end_date: date,
) -> Budget:
    return Budget.objects.create(
        owner=owner,
        category=category,
        amount=_q_money(amount),
        currency=currency.upper(),
        period=period,
        start_date=start_date,
        end_date=end_date,
    )


@transaction.atomic
def delete_budget(*, budget: Budget) -> None:
    budget.delete()


def compute_budget_progress(*, budget: Budget) -> dict:
    start_dt = timezone.make_aware(datetime.combine(budget.start_date, time.min))
    end_dt = timezone.make_aware(datetime.combine(budget.end_date, time.max))

    txs = PersonalTransaction.objects.filter(
        owner=budget.owner,
        transaction_type=PersonalTransaction.TransactionType.EXPENSE,
        category=budget.category,
        transaction_date__gte=start_dt,
        transaction_date__lte=end_dt,
    )
    spent = ZERO
    for tx in txs:
        spent += tx.amount * _fx_or_one(tx.currency, budget.currency)

    spent_q = _q_money(spent)
    remaining = _q_money(budget.amount - spent_q)
    usage_pct = _q_pct((spent_q / budget.amount) * HUNDRED) if budget.amount > ZERO else _q_pct(ZERO)
    return {
        "spent_amount": spent_q,
        "remaining_amount": remaining,
        "usage_percent": usage_pct,
        "is_exceeded": spent_q > budget.amount,
    }


@transaction.atomic
def create_goal(
    *,
    owner,
    name: str,
    target_amount: Decimal,
    current_amount: Decimal = ZERO,
    currency: str = "USD",
    target_date: date | None = None,
) -> SavingsGoal:
    status_val = (
        SavingsGoal.Status.COMPLETED
        if current_amount >= target_amount
        else SavingsGoal.Status.ACTIVE
    )
    return SavingsGoal.objects.create(
        owner=owner,
        name=name,
        target_amount=_q_money(target_amount),
        current_amount=_q_money(current_amount),
        currency=currency.upper(),
        target_date=target_date,
        status=status_val,
    )


@transaction.atomic
def update_goal(
    *,
    goal: SavingsGoal,
    name: str | None = None,
    target_amount: Decimal | None = None,
    current_amount: Decimal | None = None,
    target_date: date | None = None,
    target_date_set: bool = False,
    status: str | None = None,
) -> SavingsGoal:
    locked = SavingsGoal.objects.select_for_update().get(pk=goal.pk)
    if name is not None:
        locked.name = name
    if target_amount is not None:
        locked.target_amount = _q_money(target_amount)
    if current_amount is not None:
        locked.current_amount = _q_money(current_amount)
    if target_date_set:
        locked.target_date = target_date
    if status is not None:
        locked.status = status
    elif locked.status == SavingsGoal.Status.ACTIVE and locked.current_amount >= locked.target_amount:
        locked.status = SavingsGoal.Status.COMPLETED
    locked.save()
    return locked


@transaction.atomic
def delete_goal(*, goal: SavingsGoal) -> None:
    goal.delete()


def get_finance_summary(
    *,
    owner,
    base_currency: str = "USD",
    start_date: date | None = None,
    end_date: date | None = None,
) -> dict:
    base_ccy = base_currency.upper()
    accounts = list(FinancialAccount.objects.filter(owner=owner, is_active=True))

    total_assets = ZERO
    total_liabilities = ZERO
    for acc in accounts:
        bal = calculate_account_balance(account=acc)
        bal_base = bal * _fx_or_one(acc.currency, base_ccy)
        if bal_base >= ZERO:
            total_assets += bal_base
        else:
            total_liabilities += abs(bal_base)

    net_worth = total_assets - total_liabilities

    tx_qs = PersonalTransaction.objects.filter(owner=owner).select_related("category")
    if start_date is not None:
        tx_qs = tx_qs.filter(
            transaction_date__gte=timezone.make_aware(datetime.combine(start_date, time.min))
        )
    if end_date is not None:
        tx_qs = tx_qs.filter(
            transaction_date__lte=timezone.make_aware(datetime.combine(end_date, time.max))
        )

    period_income = ZERO
    period_expense = ZERO
    expense_by_cat: dict[str, dict] = {}

    for tx in tx_qs:
        if tx.transaction_type == PersonalTransaction.TransactionType.TRANSFER:
            continue
        amt_base = tx.amount * _fx_or_one(tx.currency, base_ccy)
        if tx.transaction_type == PersonalTransaction.TransactionType.INCOME:
            period_income += amt_base
        elif tx.transaction_type == PersonalTransaction.TransactionType.EXPENSE:
            period_expense += amt_base
            cat_key = str(tx.category_id) if tx.category_id else "uncategorized"
            entry = expense_by_cat.get(cat_key)
            if entry is None:
                entry = {
                    "category_id": str(tx.category_id) if tx.category_id else None,
                    "name_es": tx.category.name_es if tx.category else "Sin categoría",
                    "name_en": tx.category.name_en if tx.category else "Uncategorized",
                    "color": tx.category.color if tx.category else "#64748B",
                    "amount": ZERO,
                }
                expense_by_cat[cat_key] = entry
            entry["amount"] += amt_base

    net_cash_flow = period_income - period_expense
    savings_rate = (
        _q_pct((net_cash_flow / period_income) * HUNDRED)
        if period_income > ZERO
        else _q_pct(ZERO)
    )

    expense_breakdown = [
        {
            "category_id": item["category_id"],
            "name_es": item["name_es"],
            "name_en": item["name_en"],
            "color": item["color"],
            "amount": _q_money(item["amount"]),
            "share_percent": _q_pct((item["amount"] / period_expense) * HUNDRED)
            if period_expense > ZERO
            else _q_pct(ZERO),
        }
        for item in sorted(expense_by_cat.values(), key=lambda x: x["amount"], reverse=True)
    ]

    active_goals_count = SavingsGoal.objects.filter(
        owner=owner, status=SavingsGoal.Status.ACTIVE
    ).count()

    return {
        "base_currency": base_ccy,
        "total_assets": _q_money(total_assets),
        "total_liabilities": _q_money(total_liabilities),
        "net_worth": _q_money(net_worth),
        "period_income": _q_money(period_income),
        "period_expense": _q_money(period_expense),
        "net_cash_flow": _q_money(net_cash_flow),
        "savings_rate_percent": savings_rate,
        "accounts_count": len(accounts),
        "active_goals_count": active_goals_count,
        "expense_by_category": expense_breakdown,
    }
