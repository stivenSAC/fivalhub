from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.users.models import UserPreference, UserProfile


@receiver(
    post_save,
    sender=settings.AUTH_USER_MODEL,
    dispatch_uid="users.create_profile_and_preferences",
)
def create_profile_and_preferences(sender, instance, created, **kwargs) -> None:
    if not created:
        return
    UserProfile.objects.get_or_create(user=instance)
    UserPreference.objects.get_or_create(user=instance)
