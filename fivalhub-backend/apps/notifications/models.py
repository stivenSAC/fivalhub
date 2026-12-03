import uuid

from django.conf import settings
from django.db import models


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        ALERT_TRIGGERED = "ALERT_TRIGGERED", "Alert Triggered"
        PORTFOLIO = "PORTFOLIO", "Portfolio"
        FINANCE = "FINANCE", "Personal Finance"
        SYSTEM = "SYSTEM", "System"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    notification_type = models.CharField(
        max_length=24,
        choices=NotificationType.choices,
        default=NotificationType.ALERT_TRIGGERED,
        db_index=True,
    )
    title = models.CharField(max_length=160)
    message = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    read_at = models.DateTimeField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "-created_at"], name="notif_user_created_idx"),
            models.Index(fields=["user", "read_at"], name="notif_user_read_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.notification_type}: {self.title} ({self.user_id})"
