import uuid

from django.db import models


class EconomicIndicator(models.Model):
    class Frequency(models.TextChoices):
        DAILY = "DAILY", "Daily"
        WEEKLY = "WEEKLY", "Weekly"
        MONTHLY = "MONTHLY", "Monthly"
        QUARTERLY = "QUARTERLY", "Quarterly"
        ANNUAL = "ANNUAL", "Annual"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=160)
    code = models.CharField(max_length=64, db_index=True)
    country_code = models.CharField(max_length=3, db_index=True)
    unit = models.CharField(max_length=32, default="%")
    frequency = models.CharField(
        max_length=16,
        choices=Frequency.choices,
        default=Frequency.MONTHLY,
        db_index=True,
    )
    source = models.ForeignKey(
        "data_engine.DataProvider",
        on_delete=models.PROTECT,
        related_name="economic_indicators",
    )
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["country_code", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["code", "country_code", "source"],
                name="econ_indicator_unique_code_country_source",
            ),
        ]
        indexes = [
            models.Index(
                fields=["country_code", "is_active"],
                name="econ_ind_country_active_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.country_code}:{self.code} — {self.name}"


class EconomicObservation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    indicator = models.ForeignKey(
        EconomicIndicator,
        on_delete=models.CASCADE,
        related_name="observations",
    )
    period_date = models.DateField(db_index=True)
    value = models.DecimalField(max_digits=24, decimal_places=6)
    publication_date = models.DateField(null=True, blank=True)
    revision_date = models.DateField(null=True, blank=True)
    source = models.ForeignKey(
        "data_engine.DataProvider",
        on_delete=models.PROTECT,
        related_name="economic_observations",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["period_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["indicator", "period_date", "source"],
                name="econ_obs_unique_indicator_period_source",
            ),
        ]
        indexes = [
            models.Index(
                fields=["indicator", "period_date"],
                name="econ_obs_ind_period_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.indicator_id} @ {self.period_date} = {self.value}"
