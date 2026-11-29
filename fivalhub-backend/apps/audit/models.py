import uuid

from django.conf import settings
from django.db import models

from shared.exceptions import ImmutableModelError


class AuditLogQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise ImmutableModelError("AuditLog is immutable: update() is not allowed.")

    def delete(self):
        raise ImmutableModelError("AuditLog is immutable: delete() is not allowed.")


class AuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=64)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    objects = AuditLogQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.action} ({self.created_at:%Y-%m-%d %H:%M})"

    def save(self, *args, **kwargs):
        if not self._state.adding and not kwargs.get("force_insert"):
            raise ImmutableModelError("AuditLog is immutable: updates are not allowed.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ImmutableModelError("AuditLog is immutable: deletion is not allowed.")
