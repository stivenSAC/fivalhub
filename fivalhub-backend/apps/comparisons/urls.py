from django.urls import path

from apps.comparisons.views import BrokerComparisonView, InstrumentComparisonView

urlpatterns = [
    path("instruments/", InstrumentComparisonView.as_view(), name="compare-instruments"),
    path("brokers/", BrokerComparisonView.as_view(), name="compare-brokers"),
]
