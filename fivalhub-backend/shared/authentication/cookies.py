from django.middleware.csrf import CsrfViewMiddleware
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import exceptions
from rest_framework_simplejwt.authentication import JWTAuthentication

SAFE_METHODS = ("GET", "HEAD", "OPTIONS", "TRACE")


class CSRFCheck(CsrfViewMiddleware):
    def _reject(self, request, reason):
        raise exceptions.PermissionDenied(f"CSRF Failed: {reason}")


def enforce_csrf(request) -> None:
    if request.method in SAFE_METHODS:
        return
    check = CSRFCheck(get_response=lambda request: None)
    check.process_request(request)
    reason = check.process_view(request, None, (), {})
    if reason:
        raise exceptions.PermissionDenied(f"CSRF Failed: {reason}")


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        header = self.get_header(request)
        if header is None:
            raw_token = request.COOKIES.get("access_token")
            if not raw_token:
                return None
            validated_token = self.get_validated_token(raw_token)
            user = self.get_user(validated_token)
            enforce_csrf(request)
            return user, validated_token
        return super().authenticate(request)


class CookieJWTAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "shared.authentication.cookies.CookieJWTAuthentication"
    name = "cookieJWTAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "cookie",
            "name": "access_token",
        }
