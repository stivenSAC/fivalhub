from django.urls import path

from apps.personal_finance.views import (
    BudgetDetailView,
    BudgetListCreateView,
    FinanceCategoryListCreateView,
    FinanceSummaryView,
    FinancialAccountDetailView,
    FinancialAccountListCreateView,
    PersonalTransactionDetailView,
    PersonalTransactionListCreateView,
    SavingsGoalDetailView,
    SavingsGoalListCreateView,
)

urlpatterns = [
    path("summary/", FinanceSummaryView.as_view(), name="finance-summary"),
    path("accounts/", FinancialAccountListCreateView.as_view(), name="finance-accounts"),
    path(
        "accounts/<uuid:pk>/",
        FinancialAccountDetailView.as_view(),
        name="finance-account-detail",
    ),
    path("categories/", FinanceCategoryListCreateView.as_view(), name="finance-categories"),
    path(
        "transactions/",
        PersonalTransactionListCreateView.as_view(),
        name="finance-transactions",
    ),
    path(
        "transactions/<uuid:pk>/",
        PersonalTransactionDetailView.as_view(),
        name="finance-transaction-detail",
    ),
    path("budgets/", BudgetListCreateView.as_view(), name="finance-budgets"),
    path("budgets/<uuid:pk>/", BudgetDetailView.as_view(), name="finance-budget-detail"),
    path("goals/", SavingsGoalListCreateView.as_view(), name="finance-goals"),
    path("goals/<uuid:pk>/", SavingsGoalDetailView.as_view(), name="finance-goal-detail"),
]
