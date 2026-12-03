from datetime import date
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.calendar import selectors
from apps.calendar.models import EconomicEvent
from apps.calendar.serializers import EconomicEventSerializer


class EconomicEventListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calendar"],
        summary="Listar eventos macro, resultados y festivos bursátiles en zona horaria del usuario",
        parameters=[
            OpenApiParameter(
                name="tz",
                type=str,
                required=False,
                description="Zona horaria IANA (ej. America/Bogota, Europe/Madrid, UTC)",
            ),
            OpenApiParameter(name="start_date", type=str, required=False, description="YYYY-MM-DD"),
            OpenApiParameter(name="end_date", type=str, required=False, description="YYYY-MM-DD"),
            OpenApiParameter(name="country_code", type=str, required=False),
            OpenApiParameter(
                name="category",
                type=str,
                required=False,
                enum=[c for c, _ in EconomicEvent.Category.choices],
            ),
            OpenApiParameter(
                name="importance",
                type=str,
                required=False,
                enum=[i for i, _ in EconomicEvent.Importance.choices],
            ),
        ],
        responses={200: EconomicEventSerializer(many=True)},
    )
    def get(self, request):
        tz_name = (request.query_params.get("tz") or "UTC").strip()
        try:
            tz = ZoneInfo(tz_name)
        except (ZoneInfoNotFoundError, KeyError, ValueError):
            return Response(
                {
                    "error": {
                        "code": "INVALID_TIMEZONE",
                        "message": f"Invalid IANA timezone: {tz_name}",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        start_raw = request.query_params.get("start_date")
        end_raw = request.query_params.get("end_date")
        try:
            start_d = date.fromisoformat(start_raw) if start_raw else None
            end_d = date.fromisoformat(end_raw) if end_raw else None
        except ValueError:
            return Response(
                {
                    "error": {
                        "code": "INVALID_DATE",
                        "message": "Dates must be ISO format YYYY-MM-DD.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        category = request.query_params.get("category")
        if category and category.upper() not in EconomicEvent.Category.values:
            return Response(
                {
                    "error": {
                        "code": "INVALID_CATEGORY",
                        "message": "Invalid event category filter.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        importance = request.query_params.get("importance")
        if importance and importance.upper() not in EconomicEvent.Importance.values:
            return Response(
                {
                    "error": {
                        "code": "INVALID_IMPORTANCE",
                        "message": "Invalid importance filter.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        qs = selectors.list_economic_events(
            tz=tz,
            start_date=start_d,
            end_date=end_d,
            country_code=request.query_params.get("country_code"),
            category=category,
            importance=importance,
        )
        serializer = EconomicEventSerializer(qs, many=True, context={"tz": tz})
        return Response(serializer.data, status=status.HTTP_200_OK)
