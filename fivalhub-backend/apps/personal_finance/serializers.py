from decimal import Decimal

from django.db.models import Q
from django.utils import timezone
from rest_framework import serializers

from apps.personal_finance import services
from apps.personal_finance.models import (
    Budget,
    FinanceCategory,
    FinancialAccount,
    PersonalTransaction,
    SavingsGoal,
)


def _money_field(**kwargs):
    return serializers.DecimalField(
        max_digits=20, decimal_places=2, coerce_to_string=True, **kwargs
    )


def _pct_field(**kwargs):
    return serializers.DecimalField(
        max_digits=12, decimal_places=4, coerce_to_string=True, **kwargs
    )


def _unit_field(**kwargs):
    return serializers.DecimalField(
        max_digits=20, decimal_places=8, coerce_to_string=True, **kwargs
    )


class FinancialAccountSerializer(serializers.ModelSerializer):
    initial_balance = _money_field()
    current_balance = serializers.SerializerMethodField()

    class Meta:
        model = FinancialAccount
        fields = [
            "id",
            "name",
            "account_type",
            "currency",
            "initial_balance",
            "current_balance",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_current_balance(self, obj: FinancialAccount) -> str:
        return str(services.calculate_account_balance(account=obj))


class FinancialAccountCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, trim_whitespace=True)
    account_type = serializers.ChoiceField(choices=FinancialAccount.AccountType.choices)
    currency = serializers.CharField(max_length=3, min_length=3, default="USD")
    initial_balance = serializers.DecimalField(
        max_digits=20, decimal_places=2, default=Decimal("0.00")
    )

    def validate_name(self, value: str) -> str:
        if not value:
            raise serializers.ValidationError("Name cannot be empty.")
        return value

    def validate_currency(self, value: str) -> str:
        return value.upper()


class FinancialAccountUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, trim_whitespace=True, required=False)
    initial_balance = serializers.DecimalField(
        max_digits=20, decimal_places=2, required=False
    )


class FinanceCategorySerializer(serializers.ModelSerializer):
    is_system = serializers.SerializerMethodField()

    class Meta:
        model = FinanceCategory
        fields = [
            "id",
            "name_es",
            "name_en",
            "category_type",
            "icon",
            "color",
            "is_system",
        ]
        read_only_fields = fields

    def get_is_system(self, obj: FinanceCategory) -> bool:
        return obj.owner_id is None


class FinanceCategoryCreateSerializer(serializers.Serializer):
    name_es = serializers.CharField(max_length=80, trim_whitespace=True)
    name_en = serializers.CharField(max_length=80, trim_whitespace=True)
    category_type = serializers.ChoiceField(choices=FinanceCategory.CategoryType.choices)
    icon = serializers.CharField(max_length=40, required=False, allow_blank=True, default="")
    color = serializers.CharField(max_length=16, required=False, allow_blank=True, default="#0F766E")


class PersonalTransactionSerializer(serializers.ModelSerializer):
    account_id = serializers.UUIDField(read_only=True)
    account_name = serializers.SerializerMethodField()
    destination_account_id = serializers.UUIDField(read_only=True, allow_null=True)
    destination_account_name = serializers.SerializerMethodField()
    category_id = serializers.UUIDField(read_only=True, allow_null=True)
    category_name_es = serializers.SerializerMethodField()
    category_name_en = serializers.SerializerMethodField()
    amount = _money_field()
    exchange_rate = _unit_field()

    class Meta:
        model = PersonalTransaction
        fields = [
            "id",
            "transaction_type",
            "account_id",
            "account_name",
            "destination_account_id",
            "destination_account_name",
            "category_id",
            "category_name_es",
            "category_name_en",
            "amount",
            "currency",
            "exchange_rate",
            "description",
            "transaction_date",
            "created_at",
        ]
        read_only_fields = fields

    def get_account_name(self, obj: PersonalTransaction) -> str:
        return obj.account.name

    def get_destination_account_name(self, obj: PersonalTransaction) -> str | None:
        return obj.destination_account.name if obj.destination_account else None

    def get_category_name_es(self, obj: PersonalTransaction) -> str | None:
        return obj.category.name_es if obj.category else None

    def get_category_name_en(self, obj: PersonalTransaction) -> str | None:
        return obj.category.name_en if obj.category else None


class PersonalTransactionCreateSerializer(serializers.Serializer):
    transaction_type = serializers.ChoiceField(
        choices=PersonalTransaction.TransactionType.choices
    )
    account_id = serializers.UUIDField()
    destination_account_id = serializers.UUIDField(required=False, allow_null=True, default=None)
    category_id = serializers.UUIDField(required=False, allow_null=True, default=None)
    amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    exchange_rate = serializers.DecimalField(
        max_digits=20,
        decimal_places=8,
        min_value=Decimal("0.00000001"),
        required=False,
        allow_null=True,
        default=None,
    )
    description = serializers.CharField(max_length=240, required=False, allow_blank=True, default="")
    transaction_date = serializers.DateTimeField(required=False, default=timezone.now)

    def validate(self, attrs):
        user = self.context["request"].user
        account = FinancialAccount.objects.filter(
            id=attrs.pop("account_id"), owner=user, is_active=True
        ).first()
        if account is None:
            raise serializers.ValidationError({"account_id": "Account not found."})

        dest_id = attrs.pop("destination_account_id", None)
        dest_account = None
        if dest_id is not None:
            dest_account = FinancialAccount.objects.filter(
                id=dest_id, owner=user, is_active=True
            ).first()
            if dest_account is None:
                raise serializers.ValidationError(
                    {"destination_account_id": "Destination account not found."}
                )

        cat_id = attrs.pop("category_id", None)
        category = None
        if cat_id is not None:
            category = FinanceCategory.objects.filter(
                Q(owner=user) | Q(owner__isnull=True), id=cat_id
            ).first()
            if category is None:
                raise serializers.ValidationError({"category_id": "Category not found."})

        tx_type = attrs["transaction_type"]
        if tx_type == PersonalTransaction.TransactionType.TRANSFER:
            if dest_account is None:
                raise serializers.ValidationError(
                    {"destination_account_id": "Destination account is required for TRANSFER."}
                )
            if dest_account.id == account.id:
                raise serializers.ValidationError(
                    {"destination_account_id": "Destination account must differ from source account."}
                )
            if category is not None:
                raise serializers.ValidationError(
                    {"category_id": "Category must be null for TRANSFER transactions."}
                )
        else:
            if dest_account is not None:
                raise serializers.ValidationError(
                    {"destination_account_id": "Destination account is only allowed for TRANSFER."}
                )
            if category is not None and category.category_type != tx_type:
                raise serializers.ValidationError(
                    {"category_id": f"Category type must match {tx_type}."}
                )

        attrs["account"] = account
        attrs["destination_account"] = dest_account
        attrs["category"] = category
        return attrs


class BudgetSerializer(serializers.ModelSerializer):
    category_id = serializers.UUIDField(read_only=True)
    category_name_es = serializers.SerializerMethodField()
    category_name_en = serializers.SerializerMethodField()
    amount = _money_field()
    spent_amount = serializers.SerializerMethodField()
    remaining_amount = serializers.SerializerMethodField()
    usage_percent = serializers.SerializerMethodField()
    is_exceeded = serializers.SerializerMethodField()

    class Meta:
        model = Budget
        fields = [
            "id",
            "category_id",
            "category_name_es",
            "category_name_en",
            "amount",
            "currency",
            "period",
            "start_date",
            "end_date",
            "spent_amount",
            "remaining_amount",
            "usage_percent",
            "is_exceeded",
            "created_at",
        ]
        read_only_fields = fields

    def _progress(self, obj: Budget) -> dict:
        cache = getattr(obj, "_progress_cache", None)
        if cache is None:
            cache = services.compute_budget_progress(budget=obj)
            obj._progress_cache = cache
        return cache

    def get_category_name_es(self, obj: Budget) -> str:
        return obj.category.name_es

    def get_category_name_en(self, obj: Budget) -> str:
        return obj.category.name_en

    def get_spent_amount(self, obj: Budget) -> str:
        return str(self._progress(obj)["spent_amount"])

    def get_remaining_amount(self, obj: Budget) -> str:
        return str(self._progress(obj)["remaining_amount"])

    def get_usage_percent(self, obj: Budget) -> str:
        return str(self._progress(obj)["usage_percent"])

    def get_is_exceeded(self, obj: Budget) -> bool:
        return bool(self._progress(obj)["is_exceeded"])


class BudgetCreateSerializer(serializers.Serializer):
    category_id = serializers.UUIDField()
    amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    currency = serializers.CharField(max_length=3, min_length=3, default="USD")
    period = serializers.ChoiceField(choices=Budget.Period.choices, default=Budget.Period.MONTHLY)
    start_date = serializers.DateField()
    end_date = serializers.DateField()

    def validate(self, attrs):
        user = self.context["request"].user
        category = FinanceCategory.objects.filter(
            Q(owner=user) | Q(owner__isnull=True),
            id=attrs.pop("category_id"),
            category_type=FinanceCategory.CategoryType.EXPENSE,
        ).first()
        if category is None:
            raise serializers.ValidationError(
                {"category_id": "Expense category not found."}
            )
        if attrs["end_date"] < attrs["start_date"]:
            raise serializers.ValidationError(
                {"end_date": "End date must be on or after start date."}
            )
        attrs["category"] = category
        attrs["currency"] = attrs["currency"].upper()
        return attrs


class SavingsGoalSerializer(serializers.ModelSerializer):
    target_amount = _money_field()
    current_amount = _money_field()
    remaining_amount = serializers.SerializerMethodField()
    progress_percent = serializers.SerializerMethodField()

    class Meta:
        model = SavingsGoal
        fields = [
            "id",
            "name",
            "target_amount",
            "current_amount",
            "remaining_amount",
            "progress_percent",
            "currency",
            "target_date",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_remaining_amount(self, obj: SavingsGoal) -> str:
        rem = max(Decimal("0.00"), obj.target_amount - obj.current_amount)
        return str(services._q_money(rem))

    def get_progress_percent(self, obj: SavingsGoal) -> str:
        if obj.target_amount <= Decimal("0"):
            return "100.0000"
        pct = min(Decimal("100"), (obj.current_amount / obj.target_amount) * Decimal("100"))
        return str(services._q_pct(pct))


class SavingsGoalCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, trim_whitespace=True)
    target_amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01")
    )
    current_amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00")
    )
    currency = serializers.CharField(max_length=3, min_length=3, default="USD")
    target_date = serializers.DateField(required=False, allow_null=True, default=None)

    def validate_currency(self, value: str) -> str:
        return value.upper()


class SavingsGoalUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, trim_whitespace=True, required=False)
    target_amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0.01"), required=False
    )
    current_amount = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), required=False
    )
    target_date = serializers.DateField(required=False, allow_null=True)
    status = serializers.ChoiceField(choices=SavingsGoal.Status.choices, required=False)

    def validate(self, attrs):
        attrs["target_date_set"] = "target_date" in attrs
        return attrs


class ExpenseCategoryBreakdownSerializer(serializers.Serializer):
    category_id = serializers.UUIDField(allow_null=True)
    name_es = serializers.CharField()
    name_en = serializers.CharField()
    color = serializers.CharField()
    amount = _money_field()
    share_percent = _pct_field()


class FinanceSummarySerializer(serializers.Serializer):
    base_currency = serializers.CharField()
    total_assets = _money_field()
    total_liabilities = _money_field()
    net_worth = _money_field()
    period_income = _money_field()
    period_expense = _money_field()
    net_cash_flow = _money_field()
    savings_rate_percent = _pct_field()
    accounts_count = serializers.IntegerField()
    active_goals_count = serializers.IntegerField()
    expense_by_category = ExpenseCategoryBreakdownSerializer(many=True)
