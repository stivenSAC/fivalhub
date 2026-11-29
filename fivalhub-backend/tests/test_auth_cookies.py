from datetime import timedelta
from unittest.mock import patch

import pytest
from django.core import mail
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts import services
from apps.accounts.exceptions import EmailAlreadyExistsError
from apps.accounts.models import User
from apps.audit.models import AuditLog

PASSWORD = "S3cure!Pass"


@pytest.fixture
def client():
    return APIClient()


def _register(email: str, password: str = PASSWORD):
    return services.register_user(
        email=email,
        password=password,
        first_name="Ana",
        last_name="Pérez",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )


def _login(client, email: str, password: str = PASSWORD):
    return client.post(
        reverse("auth-login"),
        {"email": email, "password": password},
        format="json",
    )


@pytest.mark.django_db
def test_register_returns_201_and_creates_inactive_user(client) -> None:
    response = client.post(
        reverse("auth-register"),
        {"email": "new@example.com", "password": PASSWORD},
        format="json",
    )

    assert response.status_code == 201
    assert response.json()["email"] == "new@example.com"

    user = User.objects.get(email="new@example.com")
    assert user.is_active is False
    assert user.is_verified is False
    assert AuditLog.objects.filter(action="USER_REGISTER", user=user).exists()
    assert len(mail.outbox) == 1


@pytest.mark.django_db
def test_verify_email_activates_user(client) -> None:
    user, token = _register("verified@example.com")

    response = client.post(reverse("auth-verify-email"), {"token": token}, format="json")

    assert response.status_code == 200
    assert response.json()["verified"] is True
    user.refresh_from_db()
    assert user.is_active is True
    assert user.is_verified is True
    assert AuditLog.objects.filter(action="EMAIL_VERIFIED", user=user).exists()


@pytest.mark.django_db
def test_login_sets_http_only_and_samesite_lax_cookies(client) -> None:
    _user, token = _register("login@example.com")
    services.verify_user_email(token)

    response = _login(client, "login@example.com")

    assert response.status_code == 200
    access = response.cookies["access_token"]
    refresh = response.cookies["refresh_token"]
    assert access["httponly"] is True
    assert access["samesite"] == "Lax"
    assert access["path"] == "/"
    assert int(access["max-age"]) == 15 * 60
    assert refresh["httponly"] is True
    assert refresh["samesite"] == "Lax"
    assert refresh["path"] == "/api/v1/auth/"
    assert int(refresh["max-age"]) == 7 * 24 * 60 * 60
    assert "csrftoken" in response.cookies
    assert AuditLog.objects.filter(action="USER_LOGIN", user__email="login@example.com").exists()


@pytest.mark.django_db
def test_me_requires_access_cookie(client) -> None:
    response = client.get(reverse("users-me"))
    assert response.status_code == 401


@pytest.mark.django_db
def test_me_returns_200_with_valid_access_cookie(client) -> None:
    _user, token = _register("me@example.com")
    services.verify_user_email(token)
    assert _login(client, "me@example.com").status_code == 200

    response = client.get(reverse("users-me"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["email"] == "me@example.com"
    assert payload["profile"]["country"] == "US"
    assert payload["preference"]["preferred_language"] == "es"
    assert payload["preference"]["base_currency"] == "USD"


@pytest.mark.django_db
def test_me_rejects_expired_access_token(client) -> None:
    user, token = _register("expired@example.com")
    services.verify_user_email(token)

    access = AccessToken.for_user(user)
    access.set_exp(lifetime=timedelta(seconds=-60))
    client.cookies["access_token"] = str(access)

    response = client.get(reverse("users-me"))
    assert response.status_code == 401


@pytest.mark.django_db
def test_refresh_rotates_tokens_and_blacklists_previous(client) -> None:
    _user, token = _register("rotate@example.com")
    services.verify_user_email(token)
    assert _login(client, "rotate@example.com").status_code == 200
    old_refresh = client.cookies["refresh_token"].value

    response = client.post(reverse("auth-refresh"), {}, format="json")

    assert response.status_code == 200
    new_refresh = response.cookies["refresh_token"].value
    assert new_refresh != old_refresh
    assert client.get(reverse("users-me")).status_code == 200
    assert AuditLog.objects.filter(action="USER_TOKEN_REFRESH", user__email="rotate@example.com").exists()

    client.cookies["refresh_token"] = old_refresh
    reuse = client.post(reverse("auth-refresh"), {}, format="json")
    assert reuse.status_code == 401


@pytest.mark.django_db
def test_logout_clears_cookies_and_invalidates_session(client) -> None:
    _user, token = _register("logout@example.com")
    services.verify_user_email(token)
    assert _login(client, "logout@example.com").status_code == 200
    old_refresh = client.cookies["refresh_token"].value

    response = client.post(reverse("auth-logout"), {}, format="json")

    assert response.status_code == 200
    assert int(response.cookies["access_token"]["max-age"]) == 0
    assert int(response.cookies["refresh_token"]["max-age"]) == 0
    assert AuditLog.objects.filter(action="USER_LOGOUT", user__email="logout@example.com").exists()

    client.cookies.clear()
    assert client.get(reverse("users-me")).status_code == 401

    client.cookies["refresh_token"] = old_refresh
    assert client.post(reverse("auth-refresh"), {}, format="json").status_code == 401


@pytest.mark.django_db
def test_logout_without_token_is_idempotent(client) -> None:
    response = client.post(reverse("auth-logout"), {}, format="json")
    assert response.status_code == 200


@pytest.mark.django_db
def test_unverified_user_cannot_login(client) -> None:
    _user, _token = _register("unverified@example.com")

    response = _login(client, "unverified@example.com")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "EMAIL_NOT_VERIFIED"
    assert AuditLog.objects.filter(
        action="USER_LOGIN_FAILED",
        user__email="unverified@example.com",
    ).exists()


@pytest.mark.django_db
def test_password_reset_flow(client) -> None:
    user, token = _register("reset@example.com")
    services.verify_user_email(token)

    request_response = client.post(
        reverse("auth-password-reset"),
        {"email": "reset@example.com"},
        format="json",
    )
    assert request_response.status_code == 200
    assert AuditLog.objects.filter(action="PASSWORD_RESET", user=user).exists()

    reset_token = services.request_password_reset("reset@example.com")
    assert reset_token is not None

    confirm_response = client.post(
        reverse("auth-password-confirm"),
        {"token": reset_token, "new_password": "New!Pass1234"},
        format="json",
    )
    assert confirm_response.status_code == 200
    assert AuditLog.objects.filter(action="PASSWORD_RESET_CONFIRM", user=user).exists()

    assert _login(client, "reset@example.com", "New!Pass1234").status_code == 200


@pytest.mark.django_db
def test_password_reset_does_not_leak_unknown_email(client) -> None:
    response = client.post(
        reverse("auth-password-reset"),
        {"email": "nobody@example.com"},
        format="json",
    )
    assert response.status_code == 200
    assert len(mail.outbox) == 0


@pytest.mark.django_db
def test_csrf_required_for_cookie_authenticated_mutations() -> None:
    _user, token = _register("csrf@example.com")
    services.verify_user_email(token)

    csrf_client = APIClient(enforce_csrf_checks=True)
    assert _login(csrf_client, "csrf@example.com").status_code == 200
    assert "csrftoken" in csrf_client.cookies

    blocked = csrf_client.patch(reverse("users-me"), {"base_currency": "EUR"}, format="json")
    assert blocked.status_code == 403

    allowed = csrf_client.patch(
        reverse("users-me"),
        {"base_currency": "EUR"},
        format="json",
        HTTP_X_CSRFTOKEN=csrf_client.cookies["csrftoken"].value,
    )
    assert allowed.status_code == 200
    assert allowed.json()["preference"]["base_currency"] == "EUR"


@pytest.mark.django_db
def test_password_reset_token_cannot_be_reused(client) -> None:
    _user, token = _register("reuse-reset@example.com")
    services.verify_user_email(token)

    reset_token = services.request_password_reset("reuse-reset@example.com")
    assert reset_token is not None

    first = client.post(
        reverse("auth-password-confirm"),
        {"token": reset_token, "new_password": "New!Pass1234"},
        format="json",
    )
    assert first.status_code == 200

    reused = client.post(
        reverse("auth-password-confirm"),
        {"token": reset_token, "new_password": "Another!Pass1234"},
        format="json",
    )
    assert reused.status_code == 401
    assert reused.json()["error"]["code"] == "INVALID_TOKEN"


@pytest.mark.django_db
def test_csrf_required_for_refresh_and_logout() -> None:
    _user, token = _register("csrf-auth@example.com")
    services.verify_user_email(token)

    csrf_client = APIClient(enforce_csrf_checks=True)
    assert _login(csrf_client, "csrf-auth@example.com").status_code == 200

    refresh_blocked = csrf_client.post(reverse("auth-refresh"), {}, format="json")
    assert refresh_blocked.status_code == 403

    refresh_allowed = csrf_client.post(
        reverse("auth-refresh"),
        {},
        format="json",
        HTTP_X_CSRFTOKEN=csrf_client.cookies["csrftoken"].value,
    )
    assert refresh_allowed.status_code == 200

    logout_blocked = csrf_client.post(reverse("auth-logout"), {}, format="json")
    assert logout_blocked.status_code == 403

    logout_allowed = csrf_client.post(
        reverse("auth-logout"),
        {},
        format="json",
        HTTP_X_CSRFTOKEN=csrf_client.cookies["csrftoken"].value,
    )
    assert logout_allowed.status_code == 200


@pytest.mark.django_db
def test_register_duplicate_email_raises_domain_error() -> None:
    _register("race@example.com")

    with pytest.raises(EmailAlreadyExistsError):
        _register("RACE@example.com")


@pytest.mark.django_db
def test_me_patch_is_atomic_on_error(client) -> None:
    user, token = _register("atomic@example.com")
    services.verify_user_email(token)
    assert _login(client, "atomic@example.com").status_code == 200

    with patch("apps.users.services.update_preferences", side_effect=RuntimeError("boom")):
        with pytest.raises(RuntimeError, match="boom"):
            client.patch(
                reverse("users-me"),
                {"bio": "Should rollback", "base_currency": "EUR"},
                format="json",
            )

    user.profile.refresh_from_db()
    assert user.profile.bio == ""


@pytest.mark.django_db
def test_openapi_schema_includes_auth_and_users_paths(client) -> None:
    response = client.get(reverse("schema"), {"format": "json"})

    assert response.status_code == 200
    schema = response.json()
    assert "/api/v1/auth/login/" in schema["paths"]
    assert "/api/v1/users/me/" in schema["paths"]
