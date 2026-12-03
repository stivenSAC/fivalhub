from uuid import UUID

from django.db.models import QuerySet

from apps.alerts.models import Alert, Favorite


def list_favorites_for_user(
    *,
    user,
    object_type: str | None = None,
) -> QuerySet[Favorite]:
    qs = Favorite.objects.filter(user=user)
    if object_type:
        qs = qs.filter(object_type=object_type)
    return qs.order_by("-created_at")


def get_favorite_for_user(*, user, favorite_id: UUID) -> Favorite | None:
    return Favorite.objects.filter(id=favorite_id, user=user).first()


def list_alerts_for_user(
    *,
    user,
    is_active: bool | None = None,
) -> QuerySet[Alert]:
    qs = Alert.objects.filter(user=user).select_related("instrument")
    if is_active is not None:
        qs = qs.filter(is_active=is_active)
    return qs.order_by("-created_at")


def get_alert_for_user(*, user, alert_id: UUID) -> Alert | None:
    return Alert.objects.filter(id=alert_id, user=user).select_related("instrument").first()
