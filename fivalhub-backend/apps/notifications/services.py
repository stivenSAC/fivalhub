from django.db import transaction
from django.utils import timezone

from apps.notifications.models import Notification


@transaction.atomic
def create_notification(
    *,
    user,
    title: str,
    message: str,
    notification_type: str = Notification.NotificationType.ALERT_TRIGGERED,
    metadata: dict | None = None,
) -> Notification:
    return Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=title,
        message=message,
        metadata=metadata or {},
    )


@transaction.atomic
def set_notification_read(*, notification: Notification, is_read: bool) -> Notification:
    locked = Notification.objects.select_for_update().get(pk=notification.pk)
    locked.read_at = timezone.now() if is_read else None
    locked.save(update_fields=["read_at"])
    return locked


@transaction.atomic
def mark_all_notifications_read(*, user) -> int:
    return Notification.objects.filter(user=user, read_at__isnull=True).update(
        read_at=timezone.now()
    )
