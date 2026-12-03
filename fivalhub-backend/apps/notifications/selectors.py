from uuid import UUID

from django.db.models import QuerySet

from apps.notifications.models import Notification


def list_notifications_for_user(
    *,
    user,
    unread_only: bool = False,
) -> QuerySet[Notification]:
    qs = Notification.objects.filter(user=user)
    if unread_only:
        qs = qs.filter(read_at__isnull=True)
    return qs.order_by("-created_at")


def get_notification_for_user(*, user, notification_id: UUID) -> Notification | None:
    return Notification.objects.filter(id=notification_id, user=user).first()
