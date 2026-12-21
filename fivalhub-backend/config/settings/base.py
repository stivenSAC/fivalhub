import os
from datetime import timedelta
from pathlib import Path

from celery.schedules import crontab

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "change-me-in-production-fivalhub-dev-secret-key",
)

DEBUG = os.environ.get("DJANGO_DEBUG", "False").lower() == "true"

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if h.strip()
]

AUTH_USER_MODEL = "accounts.User"

FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:3000")

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "drf_spectacular",
    "corsheaders",
    "django_filters",
]

LOCAL_APPS = [
    "apps.accounts",
    "apps.users",
    "apps.subscriptions",
    "apps.markets",
    "apps.instruments",
    "apps.market_data",
    "apps.data_engine",
    "apps.economic_data",
    "apps.news",
    "apps.calendar",
    "apps.brokers",
    "apps.comparisons",
    "apps.calculators",
    "apps.portfolios",
    "apps.personal_finance",
    "apps.alerts",
    "apps.academy",
    "apps.intelligence",
    "apps.notifications",
    "apps.audit",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "fivalhub"),
        "USER": os.environ.get("POSTGRES_USER", "fivalhub"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "fivalhub_dev_password"),
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
    }
}

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.environ.get("REDIS_URL", "redis://localhost:6379/0"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es"
LANGUAGES = [
    ("es", "Español"),
    ("en", "English"),
]
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "shared.authentication.cookies.CookieJWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_FILTER_BACKENDS": (
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.OrderingFilter",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 25,
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "FivalHub API",
    "DESCRIPTION": "API REST modular de FivalHub (Mercados, Finanzas Personales, Portafolios, Macro, IA)",
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "ENUM_NAME_OVERRIDES": {
        "PortfolioTransactionTypeEnum": "apps.portfolios.models.PortfolioTransaction.TransactionType",
        "PersonalTransactionTypeEnum": "apps.personal_finance.models.PersonalTransaction.TransactionType",
        "InstrumentStatusEnum": "apps.instruments.models.Instrument.Status",
        "SavingsGoalStatusEnum": "apps.personal_finance.models.SavingsGoal.Status",
        "AlertFrequencyEnum": "apps.alerts.models.Alert.Frequency",
        "EconomicFrequencyEnum": "apps.economic_data.models.EconomicIndicator.Frequency",
        "NewsSourceStatusEnum": "apps.news.models.NewsSource.Status",
        "NewsCategoryEnum": "apps.news.models.NewsArticle.Category",
        "CalendarCategoryEnum": "apps.calendar.models.EconomicEvent.Category",
    },
}

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]

CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/1")
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/2")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "UTC"
ENABLE_LIVE_DISCOVERY = os.environ.get("ENABLE_LIVE_DISCOVERY", "False").lower() == "true"
CELERY_BEAT_SCHEDULE = {
    "evaluate-active-alerts-every-minute": {
        "task": "apps.alerts.tasks.evaluate_alerts_task",
        "schedule": 60.0,
    },
    "sync-top-cryptos-every-10-minutes": {
        "task": "apps.data_engine.tasks.sync_top_cryptos_task",
        "schedule": 600.0,
    },
    "sync-priority-market-quotes-every-15-minutes": {
        "task": "apps.data_engine.tasks.sync_priority_quotes_task",
        "schedule": 900.0,
    },
    "sync-rss-financial-news-every-20-minutes": {
        "task": "apps.data_engine.tasks.sync_all_rss_news_task",
        "schedule": 1200.0,
    },
    "sync-global-fx-rates-hourly": {
        "task": "apps.data_engine.tasks.sync_global_fx_task",
        "schedule": 3600.0,
    },
    "sync-full-catalog-daily-eod": {
        "task": "apps.data_engine.tasks.sync_full_catalog_daily_task",
        "schedule": crontab(hour=2, minute=15),
    },
    "sync-world-bank-macro-weekly": {
        "task": "apps.data_engine.tasks.sync_world_bank_macro_task",
        "schedule": crontab(hour=4, minute=0, day_of_week="sun"),
    },
}
