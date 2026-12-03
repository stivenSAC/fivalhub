from django.urls import path

from apps.calculators.views import (
    BreakEvenView,
    CompoundInterestView,
    CurrencyConversionView,
    DCASimulationView,
    DividendProjectionView,
    EmergencyFundView,
    InflationView,
    InvestmentReturnView,
    LoanAmortizationView,
    MortgageView,
    PositionSizeView,
    RealReturnView,
    RetirementView,
    SavedCalculationDetailView,
    SavedCalculationListCreateView,
    SavingsGoalView,
)

urlpatterns = [
    path("compound-interest/", CompoundInterestView.as_view(), name="calc-compound-interest"),
    path("loan/", LoanAmortizationView.as_view(), name="calc-loan"),
    path("investment-return/", InvestmentReturnView.as_view(), name="calc-investment-return"),
    path("inflation/", InflationView.as_view(), name="calc-inflation"),
    path("dividend/", DividendProjectionView.as_view(), name="calc-dividend"),
    path("dca/", DCASimulationView.as_view(), name="calc-dca"),
    path("mortgage/", MortgageView.as_view(), name="calc-mortgage"),
    path("retirement/", RetirementView.as_view(), name="calc-retirement"),
    path("savings-goal/", SavingsGoalView.as_view(), name="calc-savings-goal"),
    path("emergency-fund/", EmergencyFundView.as_view(), name="calc-emergency-fund"),
    path("currency-conversion/", CurrencyConversionView.as_view(), name="calc-currency-conversion"),
    path("break-even/", BreakEvenView.as_view(), name="calc-break-even"),
    path("position-size/", PositionSizeView.as_view(), name="calc-position-size"),
    path("real-return/", RealReturnView.as_view(), name="calc-real-return"),
    path("saved/", SavedCalculationListCreateView.as_view(), name="calc-saved-list"),
    path("saved/<uuid:pk>/", SavedCalculationDetailView.as_view(), name="calc-saved-detail"),
]
