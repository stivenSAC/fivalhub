import uuid

from django.db import models


class EconomicEvent(models.Model):
    class Category(models.TextChoices):
        MACRO = "MACRO", "Macroeconomic"
        EARNINGS = "EARNINGS", "Earnings"
        HOLIDAY = "HOLIDAY", "Market Holiday"
        CENTRAL_BANK = "CENTRAL_BANK", "Central Bank"

    class Importance(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    country_code = models.CharField(max_length=3, db_index=True)
    title = models.CharField(max_length=200)
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.MACRO,
        db_index=True,
    )
    importance = models.CharField(
        max_length=10,
        choices=Importance.choices,
        default=Importance.MEDIUM,
        db_index=True,
    )
    scheduled_at = models.DateTimeField(db_index=True)
    previous_value = models.CharField(max_length=40, blank=True, default="")
    consensus_value = models.CharField(max_length=40, blank=True, default="")
    actual_value = models.CharField(max_length=40, blank=True, default="")
    currency = models.CharField(max_length=3, blank=True, default="")
    source = models.ForeignKey(
        "data_engine.DataProvider",
        on_delete=models.PROTECT,
        related_name="economic_events",
    )
    instrument = models.ForeignKey(
        "instruments.Instrument",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="calendar_events",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["scheduled_at", "title"]
        indexes = [
            models.Index(
                fields=["scheduled_at", "importance"],
                name="cal_event_sched_imp_idx",
            ),
            models.Index(
                fields=["country_code", "scheduled_at"],
                name="cal_event_country_sched_idx",
            ),
            models.Index(
                fields=["category", "scheduled_at"],
                name="cal_event_cat_sched_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.country_code} {self.title} ({self.scheduled_at.isoformat()})"
