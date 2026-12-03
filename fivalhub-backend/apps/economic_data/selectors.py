from datetime import date
from uuid import UUID

from django.db.models import Count, Max, Q, QuerySet

from apps.economic_data.models import EconomicIndicator, EconomicObservation


def list_covered_countries() -> list[dict]:
    rows = (
        EconomicIndicator.objects.filter(is_active=True)
        .values("country_code")
        .annotate(
            indicators_count=Count("id", distinct=True),
            latest_period_date=Max("observations__period_date"),
        )
        .order_by("country_code")
    )
    return list(rows)


def list_indicators(
    *,
    country_code: str | None = None,
    frequency: str | None = None,
    query: str | None = None,
) -> QuerySet[EconomicIndicator]:
    qs = EconomicIndicator.objects.filter(is_active=True).select_related("source")
    if country_code:
        qs = qs.filter(country_code=country_code.upper())
    if frequency:
        qs = qs.filter(frequency=frequency.upper())
    if query:
        qs = qs.filter(
            Q(name__icontains=query)
            | Q(code__icontains=query)
            | Q(description__icontains=query)
        )
    return qs.order_by("country_code", "name")


def get_indicator_by_id(*, indicator_id: UUID) -> EconomicIndicator | None:
    return (
        EconomicIndicator.objects.filter(id=indicator_id, is_active=True)
        .select_related("source")
        .first()
    )


def get_indicator_observations(
    *,
    indicator: EconomicIndicator,
    start_date: date | None = None,
    end_date: date | None = None,
) -> QuerySet[EconomicObservation]:
    qs = indicator.observations.select_related("source")
    if start_date is not None:
        qs = qs.filter(period_date__gte=start_date)
    if end_date is not None:
        qs = qs.filter(period_date__lte=end_date)
    return qs.order_by("period_date")
