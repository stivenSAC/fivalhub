from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

from django.db import transaction
from django.utils import timezone

from apps.alerts.models import Alert, Favorite
from apps.instruments.models import Instrument
from apps.market_data.models import Quote
from apps.notifications import services as notification_services
from apps.notifications.models import Notification
from apps.portfolios.services import resolve_fx_rate

UNIT_QUANT = Decimal("0.00000001")
ZERO = Decimal("0")


def _q_unit(value: Decimal) -> Decimal:
    return value.quantize(UNIT_QUANT, rounding=ROUND_HALF_UP)


@transaction.atomic
def create_favorite(
    *,
    user,
    object_type: str,
    object_id: UUID,
) -> tuple[Favorite, bool]:
    return Favorite.objects.get_or_create(
        user=user,
        object_type=object_type,
        object_id=object_id,
    )


@transaction.atomic
def delete_favorite(*, favorite: Favorite) -> None:
    favorite.delete()


@transaction.atomic
def create_alert(
    *,
    user,
    instrument: Instrument,
    condition_type: str,
    threshold: Decimal,
    currency: str | None = None,
    frequency: str = Alert.Frequency.ONCE,
) -> Alert:
    return Alert.objects.create(
        user=user,
        instrument=instrument,
        condition_type=condition_type,
        threshold=_q_unit(threshold),
        currency=(currency or instrument.currency or "USD").upper(),
        frequency=frequency,
        is_active=True,
    )


@transaction.atomic
def update_alert(
    *,
    alert: Alert,
    threshold: Decimal | None = None,
    is_active: bool | None = None,
    frequency: str | None = None,
) -> Alert:
    locked = Alert.objects.select_for_update().get(pk=alert.pk)
    if threshold is not None:
        locked.threshold = _q_unit(threshold)
    if is_active is not None:
        locked.is_active = is_active
    if frequency is not None:
        locked.frequency = frequency
    locked.save()
    return locked


@transaction.atomic
def delete_alert(*, alert: Alert) -> None:
    alert.delete()


def _should_trigger(
    *,
    alert: Alert,
    quote: Quote,
) -> tuple[bool, Decimal | None]:
    cond = alert.condition_type

    if cond in {Alert.ConditionType.PRICE_ABOVE, Alert.ConditionType.PRICE_BELOW}:
        fx = resolve_fx_rate(from_currency=quote.currency, to_currency=alert.currency)
        if fx is None:
            return False, None
        observed = _q_unit(quote.price * fx)
        if cond == Alert.ConditionType.PRICE_ABOVE:
            return observed >= alert.threshold, observed
        return observed <= alert.threshold, observed

    if quote.change_percent is None:
        return False, None

    observed_pct = quote.change_percent
    if cond == Alert.ConditionType.CHANGE_PERCENT_UP:
        return observed_pct >= alert.threshold, observed_pct
    if cond == Alert.ConditionType.CHANGE_PERCENT_DOWN:
        target = -abs(alert.threshold) if alert.threshold > ZERO else alert.threshold
        return observed_pct <= target, observed_pct

    return False, None


def evaluate_active_alerts(*, now: datetime | None = None) -> int:
    """Evaluate all active alerts against latest valid Quotes and emit Notifications.

    Idempotent across Celery Beat retries:
    - ONCE: deactivates alert after first trigger.
    - DAILY: triggers at most once per UTC calendar day.
    - ALWAYS: skips re-triggering for the same quote market_timestamp.
    """
    current_time = now or timezone.now()
    active_ids = list(Alert.objects.filter(is_active=True).values_list("id", flat=True))
    triggered_count = 0

    for alert_id in active_ids:
        with transaction.atomic():
            alert = (
                Alert.objects.select_for_update()
                .select_related("instrument", "user")
                .filter(id=alert_id, is_active=True)
                .first()
            )
            if alert is None:
                continue

            if (
                alert.frequency == Alert.Frequency.DAILY
                and alert.last_triggered_at is not None
                and alert.last_triggered_at.date() == current_time.date()
            ):
                continue

            quote = (
                Quote.objects.filter(
                    instrument=alert.instrument,
                    validation_status=Quote.ValidationStatus.VALID,
                )
                .order_by("-market_timestamp")
                .first()
            )
            if quote is None:
                continue

            if (
                alert.frequency == Alert.Frequency.ALWAYS
                and alert.last_triggered_at is not None
                and alert.last_triggered_at >= quote.market_timestamp
            ):
                continue

            matched, observed = _should_trigger(alert=alert, quote=quote)
            if not matched or observed is None:
                continue

            title = f"{alert.instrument.name}: {alert.condition_type}"
            message = (
                f"{alert.instrument.name} reached {observed} "
                f"({alert.condition_type} {alert.threshold} {alert.currency})."
            )
            notification_services.create_notification(
                user=alert.user,
                notification_type=Notification.NotificationType.ALERT_TRIGGERED,
                title=title,
                message=message,
                metadata={
                    "alert_id": str(alert.id),
                    "instrument_id": str(alert.instrument_id),
                    "instrument_slug": alert.instrument.slug,
                    "condition_type": alert.condition_type,
                    "threshold": str(alert.threshold),
                    "observed_value": str(observed),
                    "currency": alert.currency,
                    "quote_timestamp": quote.market_timestamp.isoformat(),
                },
            )

            alert.last_triggered_at = current_time
            if alert.frequency == Alert.Frequency.ONCE:
                alert.is_active = False
            alert.save(update_fields=["last_triggered_at", "is_active", "updated_at"])
            triggered_count += 1

    return triggered_count
