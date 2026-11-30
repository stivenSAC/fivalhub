from django.urls import path

from apps.calculators.views import (
    CompoundInterestView,
    DCASimulationView,
    DividendProjectionView,
    InflationView,
    InvestmentReturnView,
    LoanAmortizationView,
)

urlpatterns = [
    path("compound-interest/", CompoundInterestView.as_view(), name="calc-compound-interest"),
    path("loan/", LoanAmortizationView.as_view(), name="calc-loan"),
    path("investment-return/", InvestmentReturnView.as_view(), name="calc-investment-return"),
    path("inflation/", InflationView.as_view(), name="calc-inflation"),
    path("dividend/", DividendProjectionView.as_view(), name="calc-dividend"),
    path("dca/", DCASimulationView.as_view(), name="calc-dca"),
]
