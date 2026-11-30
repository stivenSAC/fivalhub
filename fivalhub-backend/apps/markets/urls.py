from django.urls import path

from apps.markets.views import ExchangeListView, MarketListView, MarketOverviewView

urlpatterns = [
    path("markets/", MarketListView.as_view(), name="markets-list"),
    path("markets/overview/", MarketOverviewView.as_view(), name="markets-overview"),
    path("exchanges/", ExchangeListView.as_view(), name="exchanges-list"),
]
