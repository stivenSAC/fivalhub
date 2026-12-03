from uuid import UUID

from django.db.models import Q, QuerySet

from apps.personal_finance.models import (
    Budget,
    FinanceCategory,
    FinancialAccount,
    PersonalTransaction,
    SavingsGoal,
)


def list_accounts_for_owner(*, owner) -> QuerySet[FinancialAccount]:
    return FinancialAccount.objects.filter(owner=owner, is_active=True).order_by("name")


def get_account_for_owner(*, owner, account_id: UUID) -> FinancialAccount | None:
    return FinancialAccount.objects.filter(id=account_id, owner=owner, is_active=True).first()


def list_categories_for_owner(
    *,
    owner,
    category_type: str | None = None,
) -> QuerySet[FinanceCategory]:
    qs = FinanceCategory.objects.filter(Q(owner=owner) | Q(owner__isnull=True))
    if category_type:
        qs = qs.filter(category_type=category_type)
    return qs.order_by("category_type", "name_en")


def list_transactions_for_owner(
    *,
    owner,
    transaction_type: str | None = None,
    account_id: UUID | None = None,
) -> QuerySet[PersonalTransaction]:
    qs = PersonalTransaction.objects.filter(owner=owner).select_related(
        "account", "destination_account", "category"
    )
    if transaction_type:
        qs = qs.filter(transaction_type=transaction_type)
    if account_id:
        qs = qs.filter(Q(account_id=account_id) | Q(destination_account_id=account_id))
    return qs.order_by("-transaction_date", "-created_at")


def get_transaction_for_owner(*, owner, tx_id: UUID) -> PersonalTransaction | None:
    return (
        PersonalTransaction.objects.filter(id=tx_id, owner=owner)
        .select_related("account", "destination_account", "category")
        .first()
    )


def list_budgets_for_owner(*, owner) -> QuerySet[Budget]:
    return Budget.objects.filter(owner=owner).select_related("category").order_by("-start_date")


def get_budget_for_owner(*, owner, budget_id: UUID) -> Budget | None:
    return Budget.objects.filter(id=budget_id, owner=owner).select_related("category").first()


def list_goals_for_owner(*, owner) -> QuerySet[SavingsGoal]:
    return SavingsGoal.objects.filter(owner=owner).order_by("-created_at")


def get_goal_for_owner(*, owner, goal_id: UUID) -> SavingsGoal | None:
    return SavingsGoal.objects.filter(id=goal_id, owner=owner).first()
