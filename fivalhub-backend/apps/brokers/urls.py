from django.urls import path

from apps.brokers.views import BrokerDetailView, BrokerListView

urlpatterns = [
    path("", BrokerListView.as_view(), name="broker-list"),
    path("<slug:slug>/", BrokerDetailView.as_view(), name="broker-detail"),
]
