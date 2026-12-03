import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models


class Portfolio(models.Model):
    class PortfolioType(models.TextChoices):
        VIRTUAL = "VIRTUAL", "Virtual"
        PERSONAL = "PERSONAL", "Personal"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="portfolios",
    )
    name = models.CharField(max_length=120)
    portfolio_type = models.CharField(
        max_length=16,
        choices=PortfolioType.choices,
        db_index=True,
    )
    base_currency = models.CharField(max_length=3, default="USD")
    initial_cash = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    description = models.TextField(blank=True)
    benchmark_instrument = models.ForeignKey(
        "instruments.Instrument",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="benchmarked_portfolios",
    )
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["owner", "is_active", "portfolio_type"],
                name="portfolios_owner_active_type_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.portfolio_type})"


class PortfolioTransaction(models.Model):
    class TransactionType(models.TextChoices):
        BUY = "BUY", "Buy"
        SELL = "SELL", "Sell"
        DIVIDEND = "DIVIDEND", "Dividend"
        DEPOSIT = "DEPOSIT", "Deposit"
        WITHDRAWAL = "WITHDRAWAL", "Withdrawal"
        FEE = "FEE", "Fee"
        SPLIT_ADJUSTMENT = "SPLIT_ADJUSTMENT", "Split Adjustment"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    instrument = models.ForeignKey(
        "instruments.Instrument",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="portfolio_transactions",
    )
    transaction_type = models.CharField(
        max_length=24,
        choices=TransactionType.choices,
        db_index=True,
    )
    quantity = models.DecimalField(
        max_digits=24,
        decimal_places=8,
        default=Decimal("0"),
    )
    unit_price = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        default=Decimal("0"),
    )
    currency = models.CharField(max_length=3, default="USD")
    commission = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    exchange_rate_to_base = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        default=Decimal("1.00000000"),
    )
    transaction_date = models.DateTimeField(db_index=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]
        indexes = [
            models.Index(
                fields=["portfolio", "transaction_date"],
                name="portfolios_tx_portfolio_date_idx",
            ),
            models.Index(
                fields=["portfolio", "instrument", "transaction_date"],
                name="portfolios_tx_inst_date_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.transaction_type} {self.quantity} @ {self.unit_price} ({self.portfolio_id})"


class PortfolioAsset(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name="assets",
    )
    instrument = models.ForeignKey(
        "instruments.Instrument",
        on_delete=models.PROTECT,
        related_name="portfolio_assets",
    )
    quantity = models.DecimalField(
        max_digits=24,
        decimal_places=8,
        default=Decimal("0"),
    )
    average_cost = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        default=Decimal("0"),
    )
    invested_amount = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    realized_pnl = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["instrument__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["portfolio", "instrument"],
                name="portfolios_asset_unique_portfolio_instrument",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.portfolio_id} :: {self.instrument_id} ({self.quantity})"
