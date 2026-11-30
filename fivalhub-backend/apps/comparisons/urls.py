from django.urls import path

from apps.comparisons.views import InstrumentComparisonView

urlpatterns = [
    path("instruments/", InstrumentComparisonView.as_view(), name="compare-instruments"),
]
