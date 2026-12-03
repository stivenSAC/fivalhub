from django.contrib import admin
from django.db import connection
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckSerializer(serializers.Serializer):
    status = serializers.CharField()
    database = serializers.CharField()
    version = serializers.CharField()


class HealthCheckView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = HealthCheckSerializer

    def get(self, request):
        db_status = "ok"
        try:
            connection.ensure_connection()
        except Exception:
            db_status = "error"

        http_status = (
            status.HTTP_200_OK
            if db_status == "ok"
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )
        return Response(
            {
                "status": "ok" if db_status == "ok" else "degraded",
                "database": db_status,
                "version": "0.1.0",
            },
            status=http_status,
        )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", HealthCheckView.as_view(), name="health-check"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/users/", include("apps.users.urls")),
    path("api/v1/", include("apps.markets.urls")),
    path("api/v1/instruments/", include("apps.instruments.urls")),
    path("api/v1/calculators/", include("apps.calculators.urls")),
    path("api/v1/comparisons/", include("apps.comparisons.urls")),
    path("api/v1/portfolios/", include("apps.portfolios.urls")),
    path("api/v1/finance/", include("apps.personal_finance.urls")),
    path("api/v1/favorites/", include("apps.alerts.favorite_urls")),
    path("api/v1/alerts/", include("apps.alerts.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/economy/", include("apps.economic_data.urls")),
    path("api/v1/news/", include("apps.news.urls")),
    path("api/v1/calendar/", include("apps.calendar.urls")),
    path("api/v1/brokers/", include("apps.brokers.urls")),
    path("api/v1/academy/", include("apps.academy.urls")),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/v1/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
