import uuid

from django.db import models
from django.utils import timezone


class Quote(models.Model):
    class DataStatus(models.TextChoices):
        REALTIME = "REALTIME", "Realtime"
        DELAYED = "DELAYED", "Delayed"
        EOD = "EOD", "End of Day"
        STALE = "STALE", "Stale"

    class ValidationStatus(models.TextChoices):
        VALID = "VALID", "Valid"
        REJECTED = "REJECTED", "Rejected"
        SUSPECT = "SUSPECT", "Suspect"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    instrument = models.ForeignKey(
        "instruments.Instrument",
        on_delete=models.CASCADE,
        related_name="quotes",
    )
    provider = models.ForeignKey(
        "data_engine.DataProvider",
        on_delete=models.PROTECT,
        related_name="quotes",
    )
    price = models.DecimalField(max_digits=20, decimal_places=8)
    currency = models.CharField(max_length=3, default="USD")
    change = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    change_percent = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    volume = models.DecimalField(max_digits=24, decimal_places=4, null=True, blank=True)
    market_timestamp = models.DateTimeField(db_index=True)
    received_timestamp = models.DateTimeField(default=timezone.now)
    data_status = models.CharField(
        max_length=16,
        choices=DataStatus.choices,
        default=DataStatus.DELAYED,
    )
    validation_status = models.CharField(
        max_length=16,
        choices=ValidationStatus.choices,
        default=ValidationStatus.VALID,
    )

    class Meta:
        ordering = ["-market_timestamp"]
        indexes = [
            models.Index(fields=["instrument", "-market_timestamp"]),
        ]

    def __str__(self) -> str:
        return f"{self.instrument_id} @ {self.price} {self.currency}"


class HistoricalPrice(models.Model):
    class Interval(models.TextChoices):
        M1 = "1m", "1 Minute"
        H1 = "1h", "1 Hour"
        D1 = "1d", "1 Day"
        W1 = "1wk", "1 Week"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    instrument = models.ForeignKey(
        "instruments.Instrument",
        on_delete=models.CASCADE,
        related_name="historical_prices",
    )
    provider = models.ForeignKey(
        "data_engine.DataProvider",
        on_delete=models.PROTECT,
        related_name="historical_prices",
    )
    interval = models.CharField(max_length=8, choices=Interval.choices, default=Interval.D1)
    open = models.DecimalField(max_digits=20, decimal_places=8)
    high = models.DecimalField(max_digits=20, decimal_places=8)
    low = models.DecimalField(max_digits=20, decimal_places=8)
    close = models.DecimalField(max_digits=20, decimal_places=8)
    adjusted_close = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    volume = models.DecimalField(max_digits=24, decimal_places=4, null=True, blank=True)
    timestamp = models.DateTimeField(db_index=True)

    class Meta:
        ordering = ["timestamp"]
        constraints = [
            models.UniqueConstraint(
                fields=["instrument", "provider", "interval", "timestamp"],
                name="market_data_historical_price_unique",
            ),
        ]
        indexes = [
            models.Index(fields=["instrument", "interval", "timestamp"]),
        ]

    def __str__(self) -> str:
        return f"{self.instrument_id} [{self.interval}] {self.timestamp:%Y-%m-%d}"


class FXRate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    base_currency = models.CharField(max_length=3, db_index=True)
    quote_currency = models.CharField(max_length=3, db_index=True)
    rate = models.DecimalField(max_digits=20, decimal_places=8)
    timestamp = models.DateTimeField(db_index=True)
    provider = models.ForeignKey(
        "data_engine.DataProvider",
        on_delete=models.PROTECT,
        related_name="fx_rates",
    )
    is_eod = models.BooleanField(default=True)

    class Meta:
        ordering = ["-timestamp"]
        constraints = [
            models.UniqueConstraint(
                fields=["base_currency", "quote_currency", "timestamp", "provider"],
                name="market_data_fx_rate_unique",
            ),
        ]
        indexes = [
            models.Index(fields=["base_currency", "quote_currency", "-timestamp"]),
        ]

    def __str__(self) -> str:
        return f"{self.base_currency}/{self.quote_currency}={self.rate}"
