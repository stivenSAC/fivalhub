from decimal import Decimal

from django.utils import timezone
from rest_framework import serializers

from apps.instruments.models import Instrument
from apps.portfolios.models import Portfolio, PortfolioTransaction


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
        max_digits=24, decimal_places=8, coerce_to_string=True, **kwargs
    )


class PortfolioSerializer(serializers.ModelSerializer):
    initial_cash = _money_field()
    benchmark_instrument_id = serializers.UUIDField(read_only=True, allow_null=True)
    benchmark_instrument_slug = serializers.SerializerMethodField()
    benchmark_instrument_name = serializers.SerializerMethodField()

    class Meta:
        model = Portfolio
        fields = [
            "id",
            "name",
            "portfolio_type",
            "base_currency",
            "initial_cash",
            "description",
            "benchmark_instrument_id",
            "benchmark_instrument_slug",
            "benchmark_instrument_name",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_benchmark_instrument_slug(self, obj: Portfolio) -> str | None:
        return obj.benchmark_instrument.slug if obj.benchmark_instrument else None

    def get_benchmark_instrument_name(self, obj: Portfolio) -> str | None:
        return obj.benchmark_instrument.name if obj.benchmark_instrument else None


class PortfolioCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, trim_whitespace=True)
    portfolio_type = serializers.ChoiceField(choices=Portfolio.PortfolioType.choices)
    base_currency = serializers.CharField(max_length=3, min_length=3, default="USD")
    initial_cash = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00")
    )
    description = serializers.CharField(required=False, allow_blank=True, default="")
    benchmark_instrument_id = serializers.UUIDField(required=False, allow_null=True, default=None)
    benchmark_instrument_slug = serializers.SlugField(required=False, allow_null=True, default=None)

    def validate_name(self, value: str) -> str:
        if not value:
            raise serializers.ValidationError("Name cannot be empty.")
        return value

    def validate_base_currency(self, value: str) -> str:
        return value.upper()

    def validate(self, attrs):
        bench_id = attrs.pop("benchmark_instrument_id", None)
        bench_slug = attrs.pop("benchmark_instrument_slug", None)
        benchmark = None
        if bench_id is not None:
            benchmark = Instrument.objects.filter(id=bench_id).first()
            if benchmark is None:
                raise serializers.ValidationError(
                    {"benchmark_instrument_id": "Benchmark instrument not found."}
                )
        elif bench_slug:
            benchmark = Instrument.objects.filter(slug=bench_slug).first()
            if benchmark is None:
                raise serializers.ValidationError(
                    {"benchmark_instrument_slug": "Benchmark instrument not found."}
                )
        attrs["benchmark_instrument"] = benchmark
        return attrs


class PortfolioUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, trim_whitespace=True, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    benchmark_instrument_id = serializers.UUIDField(required=False, allow_null=True)
    benchmark_instrument_slug = serializers.SlugField(required=False, allow_null=True)

    def validate(self, attrs):
        benchmark_set = (
            "benchmark_instrument_id" in attrs or "benchmark_instrument_slug" in attrs
        )
        bench_id = attrs.pop("benchmark_instrument_id", None)
        bench_slug = attrs.pop("benchmark_instrument_slug", None)
        benchmark = None
        if bench_id is not None:
            benchmark = Instrument.objects.filter(id=bench_id).first()
            if benchmark is None:
                raise serializers.ValidationError(
                    {"benchmark_instrument_id": "Benchmark instrument not found."}
                )
        elif bench_slug:
            benchmark = Instrument.objects.filter(slug=bench_slug).first()
            if benchmark is None:
                raise serializers.ValidationError(
                    {"benchmark_instrument_slug": "Benchmark instrument not found."}
                )
        attrs["benchmark_instrument"] = benchmark
        attrs["benchmark_set"] = benchmark_set
        return attrs


class PortfolioTransactionSerializer(serializers.ModelSerializer):
    instrument_id = serializers.UUIDField(read_only=True, allow_null=True)
    instrument_slug = serializers.SerializerMethodField()
    instrument_name = serializers.SerializerMethodField()
    quantity = _unit_field()
    unit_price = _unit_field()
    commission = _money_field()
    exchange_rate_to_base = _unit_field()

    class Meta:
        model = PortfolioTransaction
        fields = [
            "id",
            "portfolio_id",
            "instrument_id",
            "instrument_slug",
            "instrument_name",
            "transaction_type",
            "quantity",
            "unit_price",
            "currency",
            "commission",
            "exchange_rate_to_base",
            "transaction_date",
            "notes",
            "created_at",
        ]
        read_only_fields = fields

    def get_instrument_slug(self, obj: PortfolioTransaction) -> str | None:
        return obj.instrument.slug if obj.instrument else None

    def get_instrument_name(self, obj: PortfolioTransaction) -> str | None:
        return obj.instrument.name if obj.instrument else None


class PortfolioTransactionCreateSerializer(serializers.Serializer):
    transaction_type = serializers.ChoiceField(
        choices=PortfolioTransaction.TransactionType.choices
    )
    instrument_id = serializers.UUIDField(required=False, allow_null=True, default=None)
    instrument_slug = serializers.SlugField(required=False, allow_null=True, default=None)
    quantity = serializers.DecimalField(
        max_digits=24, decimal_places=8, min_value=Decimal("0"), default=Decimal("0")
    )
    unit_price = serializers.DecimalField(
        max_digits=20, decimal_places=8, min_value=Decimal("0"), default=Decimal("0")
    )
    currency = serializers.CharField(
        max_length=3, min_length=3, required=False, allow_null=True, default=None
    )
    commission = serializers.DecimalField(
        max_digits=20, decimal_places=2, min_value=Decimal("0"), default=Decimal("0.00")
    )
    exchange_rate_to_base = serializers.DecimalField(
        max_digits=20,
        decimal_places=8,
        min_value=Decimal("0.00000001"),
        required=False,
        allow_null=True,
        default=None,
    )
    transaction_date = serializers.DateTimeField(required=False, default=timezone.now)
    notes = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, attrs):
        inst_id = attrs.pop("instrument_id", None)
        inst_slug = attrs.pop("instrument_slug", None)
        instrument = None
        if inst_id is not None:
            instrument = Instrument.objects.filter(id=inst_id).first()
            if instrument is None:
                raise serializers.ValidationError({"instrument_id": "Instrument not found."})
        elif inst_slug:
            instrument = Instrument.objects.filter(slug=inst_slug).first()
            if instrument is None:
                raise serializers.ValidationError({"instrument_slug": "Instrument not found."})

        tx_type = attrs["transaction_type"]
        if tx_type in {
            PortfolioTransaction.TransactionType.BUY,
            PortfolioTransaction.TransactionType.SELL,
            PortfolioTransaction.TransactionType.SPLIT_ADJUSTMENT,
        }:
            if instrument is None:
                raise serializers.ValidationError(
                    {"instrument_id": f"Instrument is required for {tx_type} transactions."}
                )
            if attrs["quantity"] <= Decimal("0"):
                raise serializers.ValidationError(
                    {"quantity": f"Quantity must be positive for {tx_type} transactions."}
                )
        elif tx_type == PortfolioTransaction.TransactionType.DIVIDEND:
            if instrument is None:
                raise serializers.ValidationError(
                    {"instrument_id": "Instrument is required for DIVIDEND transactions."}
                )
            if attrs["unit_price"] <= Decimal("0"):
                raise serializers.ValidationError(
                    {"unit_price": "Dividend amount/price must be positive."}
                )
        elif tx_type in {
            PortfolioTransaction.TransactionType.DEPOSIT,
            PortfolioTransaction.TransactionType.WITHDRAWAL,
            PortfolioTransaction.TransactionType.FEE,
        }:
            if attrs["unit_price"] <= Decimal("0"):
                raise serializers.ValidationError(
                    {"unit_price": f"Amount (unit_price) must be positive for {tx_type}."}
                )

        attrs["instrument"] = instrument
        return attrs


class PortfolioPositionSerializer(serializers.Serializer):
    instrument_id = serializers.UUIDField()
    instrument_slug = serializers.CharField()
    instrument_name = serializers.CharField()
    instrument_type = serializers.CharField()
    ticker = serializers.CharField()
    instrument_currency = serializers.CharField()
    quantity = _unit_field()
    average_cost = _unit_field()
    invested_amount = _money_field()
    realized_pnl = _money_field()
    current_price = _unit_field(allow_null=True)
    fx_rate_to_base = _unit_field(allow_null=True)
    market_price_base = _unit_field(allow_null=True)
    market_value = _money_field(allow_null=True)
    unrealized_pnl = _money_field(allow_null=True)
    unrealized_pnl_percent = _pct_field(allow_null=True)
    data_status = serializers.CharField(allow_null=True)
    price_timestamp = serializers.DateTimeField(allow_null=True)


class PerformancePointSerializer(serializers.Serializer):
    date = serializers.CharField()
    portfolio_value = _money_field()
    portfolio_return_percent = _pct_field()
    benchmark_value = _money_field(allow_null=True)
    benchmark_return_percent = _pct_field(allow_null=True)


class PortfolioPerformanceSerializer(serializers.Serializer):
    portfolio_id = serializers.UUIDField()
    portfolio_type = serializers.CharField()
    base_currency = serializers.CharField()
    cash_balance = _money_field()
    invested_amount = _money_field()
    holdings_market_value = _money_field()
    total_value = _money_field()
    unrealized_pnl = _money_field()
    realized_pnl = _money_field()
    total_pnl = _money_field()
    total_return_percent = _pct_field()
    benchmark_slug = serializers.CharField(allow_null=True)
    benchmark_name = serializers.CharField(allow_null=True)
    series = PerformancePointSerializer(many=True)


class AllocationSliceSerializer(serializers.Serializer):
    label = serializers.CharField()
    key = serializers.CharField()
    value = _money_field()
    weight_percent = _pct_field()


class PortfolioAllocationSerializer(serializers.Serializer):
    portfolio_id = serializers.UUIDField()
    base_currency = serializers.CharField()
    total_value = _money_field()
    by_asset = AllocationSliceSerializer(many=True)
    by_type = AllocationSliceSerializer(many=True)
    by_currency = AllocationSliceSerializer(many=True)
