from apps.users.models import UserPreference, UserProfile


def get_profile_for_user(user_id):
    return UserProfile.objects.select_related("user").filter(user_id=user_id).first()


def get_preferences_for_user(user_id):
    return UserPreference.objects.select_related("user").filter(user_id=user_id).first()
