from django.db import transaction

from apps.users.models import UserPreference, UserProfile


def ensure_profile_and_preferences(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    preference, _ = UserPreference.objects.get_or_create(user=user)
    return profile, preference


def update_profile(user, **fields):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    allowed = {"bio", "country", "phone_number"}
    for field, value in fields.items():
        if field not in allowed:
            raise ValueError(f"Unknown profile field: {field}")
        setattr(profile, field, value)
    profile.save(update_fields=[*fields.keys(), "updated_at"])
    return profile


def update_preferences(user, **fields):
    preference, _ = UserPreference.objects.get_or_create(user=user)
    allowed = {
        "preferred_language",
        "base_currency",
        "theme_mode",
        "display_density",
    }
    for field, value in fields.items():
        if field not in allowed:
            raise ValueError(f"Unknown preference field: {field}")
        setattr(preference, field, value)
    preference.save(update_fields=[*fields.keys(), "updated_at"])
    return preference


@transaction.atomic
def update_me(user, *, profile_fields=None, preference_fields=None):
    if profile_fields:
        user.profile = update_profile(user, **profile_fields)
    if preference_fields:
        user.preference = update_preferences(user, **preference_fields)
    return user
