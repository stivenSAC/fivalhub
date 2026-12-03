from django.urls import path

from apps.instruments.views import (
    InstrumentDetailView,
    InstrumentFundamentalsView,
    InstrumentHistoryView,
    InstrumentListView,
    InstrumentQuoteView,
)

urlpatterns = [
    path("", InstrumentListView.as_view(), name="instruments-list"),
    path("<str:id_or_slug>/", InstrumentDetailView.as_view(), name="instruments-detail"),
    path("<str:id_or_slug>/quote/", InstrumentQuoteView.as_view(), name="instruments-quote"),
    path("<str:id_or_slug>/history/", InstrumentHistoryView.as_view(), name="instruments-history"),
    path(
        "<str:id_or_slug>/fundamentals/",
        InstrumentFundamentalsView.as_view(),
        name="instruments-fundamentals",
    ),
]
