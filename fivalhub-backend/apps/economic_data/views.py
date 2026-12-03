from datetime import date

from django.core.cache import cache
from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.economic_data import selectors, services
from apps.economic_data.models import EconomicIndicator
from apps.economic_data.serializers import (
    EconomicIndicatorHistorySerializer,
    EconomicIndicatorSerializer,
    EconomyCountrySerializer,
)


class EconomyCountryListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Economy"],
        summary="Listar países con cobertura macroeconómica",
        responses={200: EconomyCountrySerializer(many=True)},
    )
    def get(self, request):
        rows = selectors.list_covered_countries()
        return Response(EconomyCountrySerializer(rows, many=True).data, status=status.HTTP_200_OK)


class EconomicIndicatorListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Economy"],
        summary="Listar indicadores macroeconómicos con última observación y procedencia",
        parameters=[
            OpenApiParameter(name="country_code", type=str, required=False),
            OpenApiParameter(
                name="frequency",
                type=str,
                required=False,
                enum=[c for c, _ in EconomicIndicator.Frequency.choices],
            ),
            OpenApiParameter(name="q", type=str, required=False),
        ],
        responses={200: EconomicIndicatorSerializer(many=True)},
    )
    def get(self, request):
        country_code = request.query_params.get("country_code")
        frequency = request.query_params.get("frequency")
        query = request.query_params.get("q")
        if frequency and frequency.upper() not in EconomicIndicator.Frequency.values:
            return Response(
                {
                    "error": {
                        "code": "INVALID_FREQUENCY",
                        "message": "Invalid frequency filter.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        qs = selectors.list_indicators(
            country_code=country_code,
            frequency=frequency,
            query=query,
        )
        return Response(
            EconomicIndicatorSerializer(qs, many=True).data,
            status=status.HTTP_200_OK,
        )


class EconomicIndicatorHistoryView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Economy"],
        summary="Consultar serie histórica de observaciones macroeconómicas",
        parameters=[
            OpenApiParameter(name="start_date", type=str, required=False, description="YYYY-MM-DD"),
            OpenApiParameter(name="end_date", type=str, required=False, description="YYYY-MM-DD"),
        ],
        responses={200: EconomicIndicatorHistorySerializer},
    )
    def get(self, request, pk):
        indicator = selectors.get_indicator_by_id(indicator_id=pk)
        if indicator is None:
            raise Http404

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

        use_cache = start_d is None and end_d is None
        cache_key = services.indicator_history_cache_key(indicator.id)
        if use_cache:
            cached = cache.get(cache_key)
            if cached is not None:
                return Response(cached, status=status.HTTP_200_OK)

        observations = selectors.get_indicator_observations(
            indicator=indicator,
            start_date=start_d,
            end_date=end_d,
        )
        payload = EconomicIndicatorHistorySerializer(
            {"indicator": indicator, "observations": observations}
        ).data

        if use_cache:
            cache.set(cache_key, payload, timeout=300)

        return Response(payload, status=status.HTTP_200_OK)
