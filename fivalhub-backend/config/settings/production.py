import os

from .base import *  # noqa: F403

DEBUG = False
ENABLE_LIVE_DISCOVERY = os.environ.get("ENABLE_LIVE_DISCOVERY", "True").lower() == "true"

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
# External HTTPS redirect is enforced by Caddy / Cloudflare. Keep disabled by default
# inside Django so internal Docker SSR calls (http://backend:8000) are not 301-redirected.
SECURE_SSL_REDIRECT = (
    os.environ.get("DJANGO_SECURE_SSL_REDIRECT", "False").lower() == "true"
)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
