import uuid

from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    bio = models.TextField(blank=True)
    country = models.CharField(max_length=2, default="US")
    phone_number = models.CharField(max_length=32, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Profile of {self.user_id}"


class UserPreference(models.Model):
    class PreferredLanguage(models.TextChoices):
        ES = "es", "Español"
        EN = "en", "English"

    class ThemeMode(models.TextChoices):
        LIGHT = "light", "Light"
        DARK = "dark", "Dark"
        SYSTEM = "system", "System"

    class DisplayDensity(models.TextChoices):
        ESSENTIAL = "essential", "Essential"
        PRO = "pro", "Pro"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="preference",
    )
    preferred_language = models.CharField(
        max_length=2,
        choices=PreferredLanguage.choices,
        default=PreferredLanguage.ES,
    )
    base_currency = models.CharField(max_length=3, default="USD")
    theme_mode = models.CharField(
        max_length=16,
        choices=ThemeMode.choices,
        default=ThemeMode.LIGHT,
    )
    display_density = models.CharField(
        max_length=16,
        choices=DisplayDensity.choices,
        default=DisplayDensity.ESSENTIAL,
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Preferences of {self.user_id}"
