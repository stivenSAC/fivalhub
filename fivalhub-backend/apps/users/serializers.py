from rest_framework import serializers

from apps.users.models import UserPreference, UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["bio", "country", "phone_number"]


class UserPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreference
        fields = ["preferred_language", "base_currency", "theme_mode", "display_density"]


class UserMeSerializer(serializers.Serializer):
    id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(read_only=True)
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True)
    is_verified = serializers.BooleanField(read_only=True)
    profile = UserProfileSerializer(read_only=True, allow_null=True)
    preference = UserPreferenceSerializer(read_only=True, allow_null=True)

    def to_representation(self, instance):
        user = instance
        profile = getattr(user, "profile", None)
        preference = getattr(user, "preference", None)
        return {
            "id": str(user.id),
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "is_verified": user.is_verified,
            "profile": UserProfileSerializer(profile).data if profile else None,
            "preference": UserPreferenceSerializer(preference).data if preference else None,
        }


class UserMeUpdateSerializer(serializers.Serializer):
    bio = serializers.CharField(required=False, allow_blank=True)
    country = serializers.RegexField(regex=r"^[A-Z]{2}$", required=False)
    phone_number = serializers.CharField(required=False, allow_blank=True, max_length=32)
    preferred_language = serializers.ChoiceField(
        choices=UserPreference.PreferredLanguage.choices,
        required=False,
    )
    base_currency = serializers.RegexField(regex=r"^[A-Z]{3}$", required=False)
    theme_mode = serializers.ChoiceField(
        choices=UserPreference.ThemeMode.choices,
        required=False,
    )
    display_density = serializers.ChoiceField(
        choices=UserPreference.DisplayDensity.choices,
        required=False,
    )
