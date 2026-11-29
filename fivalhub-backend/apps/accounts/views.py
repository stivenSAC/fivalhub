from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts import services
from apps.accounts.exceptions import AuthFlowError, InvalidTokenError
from apps.accounts.serializers import (
    AuthErrorResponseSerializer,
    DetailResponseSerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterResponseSerializer,
    RegisterSerializer,
    VerifyEmailResponseSerializer,
    VerifyEmailSerializer,
)
from shared.authentication.cookies import enforce_csrf
from shared.utils.cookies import clear_auth_cookies, set_auth_cookies, set_csrf_cookie

MAX_USER_AGENT_LENGTH = 512


def _get_client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def _get_user_agent(request):
    return (request.META.get("HTTP_USER_AGENT") or "")[:MAX_USER_AGENT_LENGTH]


def _auth_error_response(exc):
    return Response(
        {"error": {"code": exc.code, "message": exc.message}},
        status=exc.status_code,
    )


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Registrar nuevo usuario",
        request=RegisterSerializer,
        responses={201: RegisterResponseSerializer, 400: AuthErrorResponseSerializer},
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user, _verification_token = services.register_user(
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"],
                first_name=serializer.validated_data.get("first_name", ""),
                last_name=serializer.validated_data.get("last_name", ""),
                ip_address=_get_client_ip(request),
                user_agent=_get_user_agent(request),
            )
        except AuthFlowError as exc:
            return _auth_error_response(exc)
        response = Response(
            {
                "email": user.email,
                "message": "Registration successful. Check your email to verify your account.",
            },
            status=status.HTTP_201_CREATED,
        )
        set_csrf_cookie(response, request)
        return response


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Verificar correo electrónico",
        request=VerifyEmailSerializer,
        responses={200: VerifyEmailResponseSerializer, 401: AuthErrorResponseSerializer},
    )
    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = services.verify_user_email(serializer.validated_data["token"])
        except AuthFlowError as exc:
            return _auth_error_response(exc)
        return Response({"email": user.email, "verified": True}, status=status.HTTP_200_OK)


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Iniciar sesión (emite cookies HttpOnly JWT)",
        request=LoginSerializer,
        responses={
            200: DetailResponseSerializer,
            401: AuthErrorResponseSerializer,
            403: AuthErrorResponseSerializer,
        },
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            access_token, refresh_token = services.authenticate_and_issue_tokens(
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"],
                ip_address=_get_client_ip(request),
                user_agent=_get_user_agent(request),
            )
        except AuthFlowError as exc:
            return _auth_error_response(exc)
        response = Response({"detail": "Login successful."}, status=status.HTTP_200_OK)
        set_auth_cookies(response, access_token, refresh_token)
        set_csrf_cookie(response, request)
        return response


class RefreshView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Rotar tokens JWT usando cookie refresh_token",
        request=None,
        responses={200: DetailResponseSerializer, 401: AuthErrorResponseSerializer},
    )
    def post(self, request):
        enforce_csrf(request)
        refresh_token = request.COOKIES.get("refresh_token")
        if not refresh_token:
            return _auth_error_response(InvalidTokenError("Refresh token missing."))
        try:
            access_token, new_refresh_token = services.rotate_refresh_token(refresh_token)
        except AuthFlowError as exc:
            response = _auth_error_response(exc)
            clear_auth_cookies(response)
            return response
        response = Response({"detail": "Tokens rotated."}, status=status.HTTP_200_OK)
        set_auth_cookies(response, access_token, new_refresh_token)
        set_csrf_cookie(response, request)
        return response


class LogoutView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Cerrar sesión y revocar refresh_token",
        request=None,
        responses={200: DetailResponseSerializer},
    )
    def post(self, request):
        enforce_csrf(request)
        refresh_token = request.COOKIES.get("refresh_token")
        if refresh_token:
            services.logout_user(refresh_token)
        response = Response({"detail": "Logged out."}, status=status.HTTP_200_OK)
        clear_auth_cookies(response)
        return response


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Solicitar restablecimiento de contraseña",
        request=PasswordResetRequestSerializer,
        responses={200: DetailResponseSerializer},
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.request_password_reset(
            serializer.validated_data["email"],
            ip_address=_get_client_ip(request),
            user_agent=_get_user_agent(request),
        )
        return Response(
            {"detail": "If the email exists, a reset link has been sent."},
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Auth"],
        summary="Confirmar restablecimiento de contraseña",
        request=PasswordResetConfirmSerializer,
        responses={200: DetailResponseSerializer, 401: AuthErrorResponseSerializer},
    )
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.confirm_password_reset(
                serializer.validated_data["token"],
                serializer.validated_data["new_password"],
            )
        except AuthFlowError as exc:
            return _auth_error_response(exc)
        return Response({"detail": "Password updated."}, status=status.HTTP_200_OK)
