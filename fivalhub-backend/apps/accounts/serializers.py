from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.accounts.selectors import get_user_by_email


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, validators=[validate_password])
    first_name = serializers.CharField(required=False, allow_blank=True, max_length=150)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=150)

    def validate_email(self, value):
        if get_user_by_email(value) is not None:
            raise serializers.ValidationError("A user with this email already exists.")
        return value


class VerifyEmailSerializer(serializers.Serializer):
    token = serializers.CharField()


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, validators=[validate_password])


class RegisterResponseSerializer(serializers.Serializer):
    email = serializers.EmailField()
    message = serializers.CharField()


class VerifyEmailResponseSerializer(serializers.Serializer):
    email = serializers.EmailField()
    verified = serializers.BooleanField()


class DetailResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()


class AuthErrorDetailSerializer(serializers.Serializer):
    code = serializers.CharField()
    message = serializers.CharField()


class AuthErrorResponseSerializer(serializers.Serializer):
    error = AuthErrorDetailSerializer()
