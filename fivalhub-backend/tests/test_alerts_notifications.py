from datetime import timedelta
from decimal import Decimal

import pytest
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts import services as account_services
from apps.alerts.models import Alert, Favorite
from apps.alerts.services import evaluate_active_alerts
from apps.alerts.tasks import evaluate_alerts_task
from apps.data_engine.models import DataProvider
from apps.instruments.models import Instrument
from apps.market_data.models import FXRate, Quote
from apps.notifications.models import Notification


def _login(email: str, enforce_csrf: bool = False) -> APIClient:
    _user, token = account_services.register_user(
        email=email,
        password="S3cure!Password",
        first_name="Sofia",
        last_name="Alert",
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


def _seed_instruments():
    provider = DataProvider.objects.create(
        name="AlertFeed",
        code="alertfeed",
        category=DataProvider.Category.MARKET,
        base_url="https://alertfeed.example.com",
    )
    aapl = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Apple Inc.",
        slug="apple-inc",
        country_code="US",
        currency="USD",
    )
    sap = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="SAP SE",
        slug="sap-se",
        country_code="DE",
        currency="EUR",
    )
    return provider, aapl, sap


@pytest.mark.django_db
def test_favorites_alerts_notifications_require_auth() -> None:
    anon = APIClient()
    assert anon.get(reverse("favorite-list")).status_code == 401
    assert anon.get(reverse("alert-list")).status_code == 401
    assert anon.get(reverse("notification-list")).status_code == 401


@pytest.mark.django_db
def test_favorites_idempotent_create_filter_and_delete() -> None:
    client = _login("fav@example.com")
    _provider, aapl, _sap = _seed_instruments()

    first = client.post(
        reverse("favorite-list"),
        {"object_type": "INSTRUMENT", "object_id": str(aapl.id)},
        format="json",
    )
    assert first.status_code == 201
    fav_id = first.json()["id"]

    # Idempotent repeat returns 200 with same ID
    second = client.post(
        reverse("favorite-list"),
        {"object_type": "INSTRUMENT", "object_id": str(aapl.id)},
        format="json",
    )
    assert second.status_code == 200
    assert second.json()["id"] == fav_id

    # Filtering
    assert len(client.get(reverse("favorite-list"), {"object_type": "INSTRUMENT"}).json()) == 1
    assert len(client.get(reverse("favorite-list"), {"object_type": "NEWS"}).json()) == 0
    assert client.get(reverse("favorite-list"), {"object_type": "BAD"}).status_code == 400

    # Delete
    assert client.delete(reverse("favorite-detail", kwargs={"pk": fav_id})).status_code == 204
    assert not Favorite.objects.filter(id=fav_id).exists()


@pytest.mark.django_db
def test_alert_evaluation_once_daily_always_fx_and_celery_task() -> None:
    client = _login("eval@example.com")
    provider, aapl, sap = _seed_instruments()
    now = timezone.now()

    # 1) ONCE PRICE_ABOVE alert on AAPL >= 190 USD
    a1 = client.post(
        reverse("alert-list"),
        {
            "instrument_slug": aapl.slug,
            "condition_type": "PRICE_ABOVE",
            "threshold": "190.00",
            "currency": "USD",
            "frequency": "ONCE",
        },
        format="json",
    ).json()

    # 2) DAILY CHANGE_PERCENT_DOWN alert on AAPL (drop >= 3%)
    a2 = client.post(
        reverse("alert-list"),
        {
            "instrument_slug": aapl.slug,
            "condition_type": "CHANGE_PERCENT_DOWN",
            "threshold": "3.00",
            "currency": "USD",
            "frequency": "DAILY",
        },
        format="json",
    ).json()

    # 3) ALWAYS PRICE_BELOW alert on SAP (quoted in EUR, alert threshold in USD!)
    # FX EUR/USD = 1.10; quote = 100 EUR -> 110 USD <= 115 USD triggers!
    FXRate.objects.create(
        base_currency="EUR",
        quote_currency="USD",
        rate=Decimal("1.10000000"),
        timestamp=now,
        provider=provider,
    )
    a3 = client.post(
        reverse("alert-list"),
        {
            "instrument_slug": sap.slug,
            "condition_type": "PRICE_BELOW",
            "threshold": "115.00",
            "currency": "USD",
            "frequency": "ALWAYS",
        },
        format="json",
    ).json()

    Quote.objects.create(
        instrument=aapl,
        provider=provider,
        price=Decimal("195.00"),
        currency="USD",
        change_percent=Decimal("-3.5000"),
        market_timestamp=now,
    )
    Quote.objects.create(
        instrument=sap,
        provider=provider,
        price=Decimal("100.00"),
        currency="EUR",
        change_percent=Decimal("0.2000"),
        market_timestamp=now,
    )

    # First Celery task run -> all 3 alerts trigger
    triggered = evaluate_alerts_task.run()
    assert triggered == 3
    assert Notification.objects.count() == 3

    # ONCE alert was auto-deactivated
    assert Alert.objects.get(id=a1["id"]).is_active is False
    # DAILY and ALWAYS remain active
    assert Alert.objects.get(id=a2["id"]).is_active is True
    assert Alert.objects.get(id=a3["id"]).is_active is True

    # Immediate re-run is idempotent -> 0 new notifications
    assert evaluate_active_alerts(now=now + timedelta(seconds=30)) == 0
    assert Notification.objects.count() == 3

    # Newer quote on SAP triggers ALWAYS alert again, while DAILY still waits for next day
    Quote.objects.create(
        instrument=sap,
        provider=provider,
        price=Decimal("98.00"),
        currency="EUR",
        market_timestamp=now + timedelta(minutes=5),
    )
    assert evaluate_active_alerts(now=now + timedelta(minutes=6)) == 1
    assert Notification.objects.count() == 4

    # Next UTC day -> DAILY alert triggers again
    assert evaluate_active_alerts(now=now + timedelta(days=1, minutes=1)) == 1
    assert Notification.objects.count() == 5

    # Notifications API: list, unread filter, mark single read, mark all read
    unread_list = client.get(reverse("notification-list"), {"unread": "true"}).json()
    assert len(unread_list) == 5

    first_notif_id = unread_list[0]["id"]
    mark_one = client.patch(
        reverse("notification-detail", kwargs={"pk": first_notif_id}),
        {"is_read": True},
        format="json",
    )
    assert mark_one.status_code == 200
    assert mark_one.json()["is_read"] is True

    mark_all = client.post(reverse("notification-mark-all-read"), {}, format="json")
    assert mark_all.status_code == 200
    assert mark_all.json()["updated_count"] == 4
    assert client.get(reverse("notification-list"), {"unread": "true"}).json() == []


@pytest.mark.django_db
def test_alerts_favorites_notifications_anti_idor_and_csrf() -> None:
    client_a = _login("al-a@example.com")
    client_b = _login("al-b@example.com")
    provider, aapl, _sap = _seed_instruments()

    fav_a = client_a.post(
        reverse("favorite-list"),
        {"object_type": "INSTRUMENT", "object_id": str(aapl.id)},
        format="json",
    ).json()
    alert_a = client_a.post(
        reverse("alert-list"),
        {
            "instrument_slug": aapl.slug,
            "condition_type": "PRICE_ABOVE",
            "threshold": "100.00",
        },
        format="json",
    ).json()

    Quote.objects.create(
        instrument=aapl,
        provider=provider,
        price=Decimal("150.00"),
        currency="USD",
        market_timestamp=timezone.now(),
    )
    assert evaluate_active_alerts() == 1
    notif_a = client_a.get(reverse("notification-list")).json()[0]

    # User B cannot access or mutate User A's favorite, alert, or notification
    assert client_b.get(reverse("favorite-list")).json() == []
    assert client_b.delete(reverse("favorite-detail", kwargs={"pk": fav_a["id"]})).status_code == 404

    assert client_b.get(reverse("alert-list")).json() == []
    assert client_b.get(reverse("alert-detail", kwargs={"pk": alert_a["id"]})).status_code == 404
    assert (
        client_b.patch(
            reverse("alert-detail", kwargs={"pk": alert_a["id"]}),
            {"is_active": False},
            format="json",
        ).status_code
        == 404
    )
    assert client_b.delete(reverse("alert-detail", kwargs={"pk": alert_a["id"]})).status_code == 404

    assert client_b.get(reverse("notification-list")).json() == []
    assert (
        client_b.patch(
            reverse("notification-detail", kwargs={"pk": notif_a["id"]}),
            {"is_read": True},
            format="json",
        ).status_code
        == 404
    )

    # CSRF check
    csrf_client = _login("al-csrf@example.com", enforce_csrf=True)
    assert (
        csrf_client.post(
            reverse("alert-list"),
            {"instrument_slug": aapl.slug, "condition_type": "PRICE_ABOVE", "threshold": "150"},
            format="json",
        ).status_code
        == 403
    )
    token = csrf_client.cookies["csrftoken"].value
    assert (
        csrf_client.post(
            reverse("alert-list"),
            {"instrument_slug": aapl.slug, "condition_type": "PRICE_ABOVE", "threshold": "150"},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        ).status_code
        == 201
    )


@pytest.mark.django_db
def test_celery_beat_schedule_and_openapi_schema() -> None:
    schedule = settings.CELERY_BEAT_SCHEDULE
    assert "evaluate-active-alerts-every-minute" in schedule
    assert (
        schedule["evaluate-active-alerts-every-minute"]["task"]
        == "apps.alerts.tasks.evaluate_alerts_task"
    )

    client = APIClient()
    res = client.get(reverse("schema"), {"format": "json"})
    assert res.status_code == 200
    paths = res.json()["paths"]
    for path in [
        "/api/v1/favorites/",
        "/api/v1/favorites/{id}/",
        "/api/v1/alerts/",
        "/api/v1/alerts/{id}/",
        "/api/v1/notifications/",
        "/api/v1/notifications/{id}/",
        "/api/v1/notifications/mark-all-read/",
    ]:
        assert path in paths, f"Missing OpenAPI path: {path}"
