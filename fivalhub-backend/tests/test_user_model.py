import pytest
from django.db import IntegrityError

from apps.accounts.models import User
from apps.accounts.services import create_superuser, create_user
from apps.audit.models import AuditLog
from apps.audit.services import log_event
from apps.users.models import UserPreference, UserProfile
from shared.enums.roles import Role
from shared.exceptions import ImmutableModelError


@pytest.mark.django_db
def test_create_standard_user_has_secure_defaults() -> None:
    user = create_user(
        email="Alice@Example.COM",
        password="S3cure!Pass",
        first_name="Alice",
        last_name="Doe",
    )

    assert user.pk is not None
    assert user.email == "Alice@example.com"
    assert user.first_name == "Alice"
    assert user.last_name == "Doe"
    assert user.check_password("S3cure!Pass")
    assert user.is_active is False
    assert user.is_verified is False
    assert user.is_staff is False
    assert user.is_superuser is False
    assert user.role == Role.USER


@pytest.mark.django_db
def test_create_superuser_has_admin_flags() -> None:
    user = create_superuser(email="admin@fivalhub.com", password="Admin!Pass")

    assert user.is_staff is True
    assert user.is_superuser is True
    assert user.is_active is True
    assert user.is_verified is True
    assert user.role == Role.ADMIN


@pytest.mark.django_db
def test_email_is_unique_and_case_insensitive() -> None:
    create_user(email="dupe@example.com", password="Pass!1234")

    with pytest.raises(IntegrityError):
        create_user(email="DUPE@example.com", password="Pass!1234")


@pytest.mark.django_db
def test_profile_and_preferences_created_automatically() -> None:
    user = User.objects.create_user(email="auto@example.com", password="Pass!1234")

    profile = UserProfile.objects.get(user=user)
    assert profile.country == "US"
    assert profile.bio == ""
    assert profile.phone_number == ""

    preference = UserPreference.objects.get(user=user)
    assert preference.preferred_language == "es"
    assert preference.base_currency == "USD"
    assert preference.theme_mode == "light"
    assert preference.display_density == "essential"


@pytest.mark.django_db
def test_profile_and_preferences_not_duplicated_on_update() -> None:
    user = create_user(email="once@example.com", password="Pass!1234")

    user.first_name = "Updated"
    user.save(update_fields=["first_name", "updated_at"])

    assert UserProfile.objects.filter(user=user).count() == 1
    assert UserPreference.objects.filter(user=user).count() == 1


@pytest.mark.django_db
def test_audit_log_is_immutable() -> None:
    user = create_user(email="audit@example.com", password="Pass!1234")
    entry = log_event(
        user=user,
        action="USER_REGISTER",
        ip_address="192.168.1.10",
        user_agent="pytest",
        payload={"source": "test"},
    )

    entry.action = "USER_LOGIN"
    with pytest.raises(ImmutableModelError):
        entry.save()

    with pytest.raises(ImmutableModelError):
        AuditLog.objects.filter(pk=entry.pk).update(action="USER_LOGIN")

    with pytest.raises(ImmutableModelError):
        entry.delete()

    with pytest.raises(ImmutableModelError):
        AuditLog.objects.filter(pk=entry.pk).delete()

    refreshed = AuditLog.objects.get(pk=entry.pk)
    assert refreshed.action == "USER_REGISTER"
    assert refreshed.ip_address == "192.168.1.10"
    assert refreshed.payload == {"source": "test"}
