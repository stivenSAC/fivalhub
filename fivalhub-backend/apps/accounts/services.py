from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken, TokenError

from apps.accounts.exceptions import (
    AccountInactiveError,
    EmailAlreadyExistsError,
    EmailNotVerifiedError,
    InvalidCredentialsError,
    InvalidTokenError,
)
from apps.accounts.models import User
from apps.accounts.selectors import get_user_by_email, get_user_by_id
from apps.audit.services import log_event
from apps.users.services import ensure_profile_and_preferences
from shared.enums.roles import Role

EMAIL_VERIFICATION_SALT = "fivalhub.email-verification"
PASSWORD_RESET_SALT = "fivalhub.password-reset"
EMAIL_VERIFICATION_MAX_AGE = 72 * 60 * 60
PASSWORD_RESET_MAX_AGE = 60 * 60
_password_reset_token_generator = PasswordResetTokenGenerator()


@transaction.atomic
def create_user(*, email, password, first_name="", last_name="", role=Role.USER) -> User:
    user = User.objects.create_user(
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        role=role,
    )
    ensure_profile_and_preferences(user)
    return user


@transaction.atomic
def create_superuser(*, email, password, first_name="", last_name="") -> User:
    user = User.objects.create_superuser(
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
    )
    ensure_profile_and_preferences(user)
    return user


def _make_signed_token(salt: str, value: str) -> str:
    return TimestampSigner(salt=salt).sign(value)


def _read_signed_token(salt: str, token: str, max_age: int) -> str:
    try:
        return TimestampSigner(salt=salt).unsign(token, max_age=max_age)
    except (BadSignature, SignatureExpired) as exc:
        raise InvalidTokenError("Invalid or expired token.") from exc


def _send_email(subject: str, body: str, recipients: list[str]) -> None:
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, recipients)


@transaction.atomic
def register_user(
    *,
    email,
    password,
    first_name="",
    last_name="",
    ip_address=None,
    user_agent=None,
):
    try:
        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
    except IntegrityError as exc:
        raise EmailAlreadyExistsError("A user with this email already exists.") from exc
    ensure_profile_and_preferences(user)
    verification_token = _make_signed_token(EMAIL_VERIFICATION_SALT, str(user.id))
    verification_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"
    _send_email(
        "Verifica tu correo electrónico — FivalHub",
        f"Confirma tu cuenta en: {verification_url}",
        [user.email],
    )
    log_event(
        user=user,
        action="USER_REGISTER",
        ip_address=ip_address,
        user_agent=user_agent,
        payload={"email": user.email},
    )
    return user, verification_token


def verify_user_email(token: str) -> User:
    user_id = _read_signed_token(EMAIL_VERIFICATION_SALT, token, max_age=EMAIL_VERIFICATION_MAX_AGE)
    user = get_user_by_id(user_id)
    if user is None:
        raise InvalidTokenError("Invalid token: user does not exist.")
    if not user.is_verified:
        user.is_verified = True
        user.is_active = True
        user.save(update_fields=["is_verified", "is_active", "updated_at"])
        log_event(user=user, action="EMAIL_VERIFIED", payload={"email": user.email})
    return user


def authenticate_and_issue_tokens(*, email, password, ip_address=None, user_agent=None):
    user = get_user_by_email(email)
    if user is None or not user.check_password(password):
        log_event(
            user=user,
            action="USER_LOGIN_FAILED",
            ip_address=ip_address,
            user_agent=user_agent,
            payload={"email": email, "reason": "invalid_credentials"},
        )
        raise InvalidCredentialsError("Invalid email or password.")
    if not user.is_verified:
        log_event(
            user=user,
            action="USER_LOGIN_FAILED",
            ip_address=ip_address,
            user_agent=user_agent,
            payload={"email": email, "reason": "email_not_verified"},
        )
        raise EmailNotVerifiedError("Email is not verified.")
    if not user.is_active:
        log_event(
            user=user,
            action="USER_LOGIN_FAILED",
            ip_address=ip_address,
            user_agent=user_agent,
            payload={"email": email, "reason": "account_inactive"},
        )
        raise AccountInactiveError("Account is inactive.")
    refresh = RefreshToken.for_user(user)
    user.last_login = timezone.now()
    user.save(update_fields=["last_login", "updated_at"])
    log_event(
        user=user,
        action="USER_LOGIN",
        ip_address=ip_address,
        user_agent=user_agent,
        payload={"email": user.email},
    )
    return str(refresh.access_token), str(refresh)


def rotate_refresh_token(refresh_token_str: str):
    try:
        token = RefreshToken(refresh_token_str)
        token.blacklist()
        user_id = token["user_id"]
    except TokenError as exc:
        raise InvalidTokenError("Invalid or expired refresh token.") from exc
    user = get_user_by_id(user_id)
    if user is None or not user.is_active:
        raise InvalidTokenError("User is no longer active.")
    new_refresh = RefreshToken.for_user(user)
    log_event(user=user, action="USER_TOKEN_REFRESH", payload={"email": user.email})
    return str(new_refresh.access_token), str(new_refresh)


def logout_user(refresh_token_str: str, user=None) -> None:
    audit_user = user
    try:
        token = RefreshToken(refresh_token_str)
        token.blacklist()
        if audit_user is None:
            audit_user = get_user_by_id(token["user_id"])
    except TokenError:
        pass
    if audit_user is not None:
        log_event(user=audit_user, action="USER_LOGOUT", payload={"email": audit_user.email})


def request_password_reset(email: str, *, ip_address=None, user_agent=None):
    user = get_user_by_email(email)
    if user is None:
        return None
    reset_secret = _password_reset_token_generator.make_token(user)
    token = _make_signed_token(PASSWORD_RESET_SALT, f"{user.id}:{reset_secret}")
    reset_url = f"{settings.FRONTEND_URL}/password/confirm?token={token}"
    _send_email(
        "Restablece tu contraseña — FivalHub",
        f"Restablece tu contraseña en: {reset_url}",
        [user.email],
    )
    log_event(
        user=user,
        action="PASSWORD_RESET",
        ip_address=ip_address,
        user_agent=user_agent,
        payload={"email": user.email},
    )
    return token


def confirm_password_reset(token: str, new_password: str) -> User:
    raw_payload = _read_signed_token(
        PASSWORD_RESET_SALT,
        token,
        max_age=PASSWORD_RESET_MAX_AGE,
    )
    try:
        user_id, reset_secret = raw_payload.split(":", 1)
    except ValueError as exc:
        raise InvalidTokenError("Invalid or expired token.") from exc
    user = get_user_by_id(user_id)
    if user is None or not _password_reset_token_generator.check_token(user, reset_secret):
        raise InvalidTokenError("Invalid or expired token.")
    user.set_password(new_password)
    user.save(update_fields=["password", "updated_at"])
    log_event(user=user, action="PASSWORD_RESET_CONFIRM", payload={"email": user.email})
    return user
