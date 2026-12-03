import uuid

from django.conf import settings
from django.db import models


class Favorite(models.Model):
    class ObjectType(models.TextChoices):
        INSTRUMENT = "INSTRUMENT", "Instrument"
        NEWS = "NEWS", "News"
        INDICATOR = "INDICATOR", "Indicator"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    object_type = models.CharField(
        max_length=20,
        choices=ObjectType.choices,
        db_index=True,
    )
    object_id = models.UUIDField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "object_type", "object_id"],
                name="alerts_favorite_unique_user_object",
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "object_type"],
                name="alerts_fav_user_type_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} :: {self.object_type}:{self.object_id}"


class Alert(models.Model):
    class ConditionType(models.TextChoices):
        PRICE_ABOVE = "PRICE_ABOVE", "Price Above"
        PRICE_BELOW = "PRICE_BELOW", "Price Below"
        CHANGE_PERCENT_UP = "CHANGE_PERCENT_UP", "Change % Up"
        CHANGE_PERCENT_DOWN = "CHANGE_PERCENT_DOWN", "Change % Down"

    class Frequency(models.TextChoices):
        ONCE = "ONCE", "Once"
        DAILY = "DAILY", "Daily"
        ALWAYS = "ALWAYS", "Always"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="alerts",
    )
    instrument = models.ForeignKey(
        "instruments.Instrument",
        on_delete=models.CASCADE,
        related_name="alerts",
    )
    condition_type = models.CharField(
        max_length=24,
        choices=ConditionType.choices,
        db_index=True,
    )
    threshold = models.DecimalField(max_digits=20, decimal_places=8)
    currency = models.CharField(max_length=3, default="USD")
    is_active = models.BooleanField(default=True, db_index=True)
    frequency = models.CharField(
        max_length=12,
        choices=Frequency.choices,
        default=Frequency.ONCE,
    )
    last_triggered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "is_active"],
                name="alerts_alert_user_active_idx",
            ),
            models.Index(
                fields=["is_active", "instrument"],
                name="alerts_alert_active_inst_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.instrument_id} {self.condition_type} {self.threshold}"
