from django.urls import path

from apps.economic_data.views import (
    EconomicIndicatorHistoryView,
    EconomicIndicatorListView,
    EconomyCountryListView,
)

urlpatterns = [
    path("countries/", EconomyCountryListView.as_view(), name="economy-countries"),
    path("indicators/", EconomicIndicatorListView.as_view(), name="economy-indicators"),
    path(
        "indicators/<uuid:pk>/history/",
        EconomicIndicatorHistoryView.as_view(),
        name="economy-indicator-history",
    ),
]
