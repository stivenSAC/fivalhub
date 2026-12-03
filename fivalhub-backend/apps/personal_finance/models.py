import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q


class FinancialAccount(models.Model):
    class AccountType(models.TextChoices):
        BANK = "BANK", "Bank"
        CASH = "CASH", "Cash"
        CREDIT_CARD = "CREDIT_CARD", "Credit Card"
        BROKER_CASH = "BROKER_CASH", "Broker Cash"
        LOAN = "LOAN", "Loan"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="financial_accounts",
    )
    name = models.CharField(max_length=120)
    account_type = models.CharField(
        max_length=20,
        choices=AccountType.choices,
        db_index=True,
    )
    currency = models.CharField(max_length=3, default="USD")
    initial_balance = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(
                fields=["owner", "is_active"],
                name="pf_account_owner_active_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.account_type} {self.currency})"


class FinanceCategory(models.Model):
    class CategoryType(models.TextChoices):
        INCOME = "INCOME", "Income"
        EXPENSE = "EXPENSE", "Expense"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="finance_categories",
    )
    name_es = models.CharField(max_length=80)
    name_en = models.CharField(max_length=80)
    category_type = models.CharField(
        max_length=16,
        choices=CategoryType.choices,
        db_index=True,
    )
    icon = models.CharField(max_length=40, blank=True, default="")
    color = models.CharField(max_length=16, blank=True, default="#0F766E")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category_type", "name_en"]
        indexes = [
            models.Index(
                fields=["owner", "category_type"],
                name="pf_cat_owner_type_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name_en} ({self.category_type})"


class PersonalTransaction(models.Model):
    class TransactionType(models.TextChoices):
        INCOME = "INCOME", "Income"
        EXPENSE = "EXPENSE", "Expense"
        TRANSFER = "TRANSFER", "Transfer"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="personal_transactions",
    )
    transaction_type = models.CharField(
        max_length=16,
        choices=TransactionType.choices,
        db_index=True,
    )
    account = models.ForeignKey(
        FinancialAccount,
        on_delete=models.PROTECT,
        related_name="transactions",
    )
    destination_account = models.ForeignKey(
        FinancialAccount,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="incoming_transfers",
    )
    category = models.ForeignKey(
        FinanceCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
    )
    amount = models.DecimalField(max_digits=20, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    exchange_rate = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        default=Decimal("1.00000000"),
    )
    description = models.CharField(max_length=240, blank=True, default="")
    transaction_date = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=Decimal("0")),
                name="pf_tx_amount_positive",
            ),
        ]
        indexes = [
            models.Index(
                fields=["owner", "-transaction_date"],
                name="pf_tx_owner_date_idx",
            ),
            models.Index(
                fields=["owner", "transaction_type", "transaction_date"],
                name="pf_tx_owner_type_date_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.transaction_type} {self.amount} {self.currency}"


class Budget(models.Model):
    class Period(models.TextChoices):
        MONTHLY = "MONTHLY", "Monthly"
        YEARLY = "YEARLY", "Yearly"
        CUSTOM = "CUSTOM", "Custom"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="budgets",
    )
    category = models.ForeignKey(
        FinanceCategory,
        on_delete=models.CASCADE,
        related_name="budgets",
    )
    amount = models.DecimalField(max_digits=20, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    period = models.CharField(
        max_length=16,
        choices=Period.choices,
        default=Period.MONTHLY,
    )
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date", "-created_at"]
        indexes = [
            models.Index(
                fields=["owner", "start_date", "end_date"],
                name="pf_budget_owner_dates_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"Budget {self.category_id} ({self.amount} {self.currency})"


class SavingsGoal(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"
        PAUSED = "PAUSED", "Paused"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="savings_goals",
    )
    name = models.CharField(max_length=120)
    target_amount = models.DecimalField(max_digits=20, decimal_places=2)
    current_amount = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    currency = models.CharField(max_length=3, default="USD")
    target_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["owner", "status"],
                name="pf_goal_owner_status_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.current_amount}/{self.target_amount} {self.currency})"
