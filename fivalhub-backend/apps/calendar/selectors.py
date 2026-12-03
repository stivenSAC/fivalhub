from datetime import date, datetime, time, timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.db.models import QuerySet

from apps.calendar.models import EconomicEvent


def list_economic_events(
    *,
    tz: ZoneInfo,
    start_date: date | None = None,
    end_date: date | None = None,
    country_code: str | None = None,
    category: str | None = None,
    importance: str | None = None,
) -> QuerySet[EconomicEvent]:
    qs = EconomicEvent.objects.select_related("source", "instrument")
    if start_date is not None:
        local_start = datetime.combine(start_date, time.min, tzinfo=tz)
        qs = qs.filter(scheduled_at__gte=local_start.astimezone(dt_timezone.utc))
    if end_date is not None:
        local_end = datetime.combine(end_date, time.max, tzinfo=tz)
        qs = qs.filter(scheduled_at__lte=local_end.astimezone(dt_timezone.utc))
    if country_code:
        qs = qs.filter(country_code=country_code.upper())
    if category:
        qs = qs.filter(category=category.upper())
    if importance:
        qs = qs.filter(importance=importance.upper())
    return qs.order_by("scheduled_at", "title")
