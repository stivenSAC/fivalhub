from uuid import UUID

from django.db.models import QuerySet

from apps.calculators.models import SavedCalculation


def list_saved_calculations_for_user(
    *,
    user,
    calculator_type: str | None = None,
) -> QuerySet[SavedCalculation]:
    queryset = SavedCalculation.objects.filter(user=user)
    if calculator_type:
        queryset = queryset.filter(calculator_type=calculator_type)
    return queryset


def get_saved_calculation_for_user(
    *,
    user,
    calculation_id: UUID,
) -> SavedCalculation | None:
    return SavedCalculation.objects.filter(id=calculation_id, user=user).first()
