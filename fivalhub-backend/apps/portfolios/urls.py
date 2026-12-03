from django.urls import path

from apps.portfolios.views import (
    PortfolioAllocationView,
    PortfolioDetailView,
    PortfolioListCreateView,
    PortfolioPerformanceView,
    PortfolioPositionsView,
    PortfolioTransactionListCreateView,
)

urlpatterns = [
    path("", PortfolioListCreateView.as_view(), name="portfolio-list"),
    path("<uuid:pk>/", PortfolioDetailView.as_view(), name="portfolio-detail"),
    path(
        "<uuid:pk>/transactions/",
        PortfolioTransactionListCreateView.as_view(),
        name="portfolio-transactions",
    ),
    path("<uuid:pk>/positions/", PortfolioPositionsView.as_view(), name="portfolio-positions"),
    path(
        "<uuid:pk>/performance/",
        PortfolioPerformanceView.as_view(),
        name="portfolio-performance",
    ),
    path("<uuid:pk>/allocation/", PortfolioAllocationView.as_view(), name="portfolio-allocation"),
]
