from datetime import date
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts import services as account_services
from apps.personal_finance.models import FinancialAccount


def _login(email: str, enforce_csrf: bool = False) -> APIClient:
    _user, token = account_services.register_user(
        email=email,
        password="S3cure!Password",
        first_name="Luis",
        last_name="Finance",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    account_services.verify_user_email(token)
    api_client = APIClient(enforce_csrf_checks=enforce_csrf)
    assert (
        api_client.post(
            reverse("auth-login"),
            {"email": email, "password": "S3cure!Password"},
            format="json",
        ).status_code
        == 200
    )
    return api_client


@pytest.mark.django_db
def test_finance_endpoints_require_authentication() -> None:
    anon = APIClient()
    for name in [
        "finance-summary",
        "finance-accounts",
        "finance-categories",
        "finance-transactions",
        "finance-budgets",
        "finance-goals",
    ]:
        assert anon.get(reverse(name)).status_code == 401


@pytest.mark.django_db
def test_unified_ledger_transfers_net_worth_budgets_and_goals() -> None:
    client = _login("ledger@example.com")

    # Create BANK (+2000) and CREDIT_CARD (-500) -> Net worth = 1500
    bank = client.post(
        reverse("finance-accounts"),
        {
            "name": "Main Checking",
            "account_type": "BANK",
            "currency": "USD",
            "initial_balance": "2000.00",
        },
        format="json",
    ).json()
    card = client.post(
        reverse("finance-accounts"),
        {
            "name": "Visa Card",
            "account_type": "CREDIT_CARD",
            "currency": "USD",
            "initial_balance": "-500.00",
        },
        format="json",
    ).json()

    # Create INCOME and EXPENSE categories
    salary_cat = client.post(
        reverse("finance-categories"),
        {"name_es": "Salario", "name_en": "Salary", "category_type": "INCOME"},
        format="json",
    ).json()
    food_cat = client.post(
        reverse("finance-categories"),
        {"name_es": "Comida", "name_en": "Food", "category_type": "EXPENSE"},
        format="json",
    ).json()

    now_iso = timezone.now().isoformat()

    # INCOME: +1000 to BANK
    inc_res = client.post(
        reverse("finance-transactions"),
        {
            "transaction_type": "INCOME",
            "account_id": bank["id"],
            "category_id": salary_cat["id"],
            "amount": "1000.00",
            "description": "Monthly payroll",
            "transaction_date": now_iso,
        },
        format="json",
    )
    assert inc_res.status_code == 201

    # EXPENSE: -300 on BANK (Food)
    exp_res = client.post(
        reverse("finance-transactions"),
        {
            "transaction_type": "EXPENSE",
            "account_id": bank["id"],
            "category_id": food_cat["id"],
            "amount": "300.00",
            "description": "Groceries",
            "transaction_date": now_iso,
        },
        format="json",
    )
    assert exp_res.status_code == 201

    # TRANSFER: 500 from BANK to CREDIT_CARD (pays off card without inflating income/expense!)
    tr_res = client.post(
        reverse("finance-transactions"),
        {
            "transaction_type": "TRANSFER",
            "account_id": bank["id"],
            "destination_account_id": card["id"],
            "amount": "500.00",
            "description": "Pay Visa",
            "transaction_date": now_iso,
        },
        format="json",
    )
    assert tr_res.status_code == 201

    # Validation edge cases:
    # 1) TRANSFER to same account -> 400
    assert (
        client.post(
            reverse("finance-transactions"),
            {
                "transaction_type": "TRANSFER",
                "account_id": bank["id"],
                "destination_account_id": bank["id"],
                "amount": "50.00",
            },
            format="json",
        ).status_code
        == 400
    )
    # 2) EXPENSE with INCOME category -> 400
    assert (
        client.post(
            reverse("finance-transactions"),
            {
                "transaction_type": "EXPENSE",
                "account_id": bank["id"],
                "category_id": salary_cat["id"],
                "amount": "50.00",
            },
            format="json",
        ).status_code
        == 400
    )
    # 3) Zero amount -> 400
    assert (
        client.post(
            reverse("finance-transactions"),
            {
                "transaction_type": "EXPENSE",
                "account_id": bank["id"],
                "amount": "0.00",
            },
            format="json",
        ).status_code
        == 400
    )

    # Verify account balances: BANK = 2000 + 1000 - 300 - 500 = 2200; CARD = -500 + 500 = 0.00
    bank_detail = client.get(
        reverse("finance-account-detail", kwargs={"pk": bank["id"]})
    ).json()
    card_detail = client.get(
        reverse("finance-account-detail", kwargs={"pk": card["id"]})
    ).json()
    assert bank_detail["current_balance"] == "2200.00"
    assert card_detail["current_balance"] == "0.00"

    # Verify summary: net_worth = 2200, income = 1000, expense = 300, cash_flow = 700, savings_rate = 70%
    summary = client.get(reverse("finance-summary")).json()
    assert summary["net_worth"] == "2200.00"
    assert summary["total_assets"] == "2200.00"
    assert summary["total_liabilities"] == "0.00"
    assert summary["period_income"] == "1000.00"
    assert summary["period_expense"] == "300.00"
    assert summary["net_cash_flow"] == "700.00"
    assert summary["savings_rate_percent"] == "70.0000"
    assert len(summary["expense_by_category"]) == 1
    assert summary["expense_by_category"][0]["amount"] == "300.00"

    # Budget on Food: limit 250 -> spent 300 -> exceeded!
    today = date.today()
    budget = client.post(
        reverse("finance-budgets"),
        {
            "category_id": food_cat["id"],
            "amount": "250.00",
            "currency": "USD",
            "period": "MONTHLY",
            "start_date": date(today.year, today.month, 1).isoformat(),
            "end_date": date(today.year, today.month, 28).isoformat(),
        },
        format="json",
    )
    assert budget.status_code == 201
    b_data = budget.json()
    assert b_data["spent_amount"] == "300.00"
    assert b_data["remaining_amount"] == "-50.00"
    assert b_data["is_exceeded"] is True

    # Savings Goal: target 1000, current 400 -> 40%; patch to 1000 -> COMPLETED
    goal = client.post(
        reverse("finance-goals"),
        {
            "name": "Emergency Buffer",
            "target_amount": "1000.00",
            "current_amount": "400.00",
            "currency": "USD",
        },
        format="json",
    ).json()
    assert goal["status"] == "ACTIVE"
    assert goal["progress_percent"] == "40.0000"

    patched_goal = client.patch(
        reverse("finance-goal-detail", kwargs={"pk": goal["id"]}),
        {"current_amount": "1000.00"},
        format="json",
    ).json()
    assert patched_goal["status"] == "COMPLETED"
    assert patched_goal["progress_percent"] == "100.0000"
    assert patched_goal["remaining_amount"] == "0.00"


@pytest.mark.django_db
def test_cross_currency_transfer_reconciles_accurately() -> None:
    client = _login("fx-transfer@example.com")
    usd_acc = client.post(
        reverse("finance-accounts"),
        {"name": "USD Bank", "account_type": "BANK", "currency": "USD", "initial_balance": "1000.00"},
        format="json",
    ).json()
    eur_acc = client.post(
        reverse("finance-accounts"),
        {"name": "EUR Bank", "account_type": "BANK", "currency": "EUR", "initial_balance": "0.00"},
        format="json",
    ).json()

    # Transfer 100 USD -> EUR at 0.92 => USD = 900.00, EUR = 92.00
    res = client.post(
        reverse("finance-transactions"),
        {
            "transaction_type": "TRANSFER",
            "account_id": usd_acc["id"],
            "destination_account_id": eur_acc["id"],
            "amount": "100.00",
            "exchange_rate": "0.92",
        },
        format="json",
    )
    assert res.status_code == 201
    assert (
        client.get(reverse("finance-account-detail", kwargs={"pk": usd_acc["id"]})).json()[
            "current_balance"
        ]
        == "900.00"
    )
    assert (
        client.get(reverse("finance-account-detail", kwargs={"pk": eur_acc["id"]})).json()[
            "current_balance"
        ]
        == "92.00"
    )


@pytest.mark.django_db
def test_personal_finance_anti_idor_and_csrf() -> None:
    client_a = _login("pf-a@example.com")
    client_b = _login("pf-b@example.com")

    acc_a = client_a.post(
        reverse("finance-accounts"),
        {"name": "Secret Bank", "account_type": "BANK", "initial_balance": "5000.00"},
        format="json",
    ).json()
    tx_a = client_a.post(
        reverse("finance-transactions"),
        {"transaction_type": "INCOME", "account_id": acc_a["id"], "amount": "100.00"},
        format="json",
    ).json()
    goal_a = client_a.post(
        reverse("finance-goals"),
        {"name": "House", "target_amount": "50000.00"},
        format="json",
    ).json()

    # User B cannot read/update/delete User A's resources
    assert client_b.get(reverse("finance-accounts")).json() == []
    assert client_b.get(reverse("finance-account-detail", kwargs={"pk": acc_a["id"]})).status_code == 404
    assert (
        client_b.patch(
            reverse("finance-account-detail", kwargs={"pk": acc_a["id"]}),
            {"name": "Stolen"},
            format="json",
        ).status_code
        == 404
    )
    assert client_b.delete(reverse("finance-account-detail", kwargs={"pk": acc_a["id"]})).status_code == 404
    assert client_b.delete(reverse("finance-transaction-detail", kwargs={"pk": tx_a["id"]})).status_code == 404
    assert (
        client_b.patch(
            reverse("finance-goal-detail", kwargs={"pk": goal_a["id"]}),
            {"current_amount": "100.00"},
            format="json",
        ).status_code
        == 404
    )
    assert client_b.delete(reverse("finance-goal-detail", kwargs={"pk": goal_a["id"]})).status_code == 404

    # Cross-user FK reference IDOR: User B cannot post a transaction on User A's account
    cross_tx = client_b.post(
        reverse("finance-transactions"),
        {"transaction_type": "EXPENSE", "account_id": acc_a["id"], "amount": "50.00"},
        format="json",
    )
    assert cross_tx.status_code == 400
    assert FinancialAccount.objects.filter(id=acc_a["id"], is_active=True).exists()

    # CSRF check
    csrf_client = _login("pf-csrf@example.com", enforce_csrf=True)
    assert (
        csrf_client.post(
            reverse("finance-accounts"),
            {"name": "Blocked", "account_type": "CASH"},
            format="json",
        ).status_code
        == 403
    )
    token = csrf_client.cookies["csrftoken"].value
    assert (
        csrf_client.post(
            reverse("finance-accounts"),
            {"name": "Allowed", "account_type": "CASH"},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        ).status_code
        == 201
    )


@pytest.mark.django_db
def test_openapi_schema_includes_personal_finance_endpoints() -> None:
    client = APIClient()
    res = client.get(reverse("schema"), {"format": "json"})
    assert res.status_code == 200
    paths = res.json()["paths"]
    for path in [
        "/api/v1/finance/summary/",
        "/api/v1/finance/accounts/",
        "/api/v1/finance/categories/",
        "/api/v1/finance/transactions/",
        "/api/v1/finance/budgets/",
        "/api/v1/finance/goals/",
    ]:
        assert path in paths, f"Missing OpenAPI path: {path}"
