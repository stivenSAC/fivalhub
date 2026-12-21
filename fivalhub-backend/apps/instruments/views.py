from datetime import datetime

from django.conf import settings
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.data_engine.sync_services import discover_and_ingest_symbol
from apps.instruments.selectors import get_instrument_by_id_or_slug, search_instruments
from apps.instruments.serializers import (
    InstrumentDetailSerializer,
    InstrumentFundamentalsSerializer,
    InstrumentListSerializer,
)
from apps.market_data.models import HistoricalPrice
from apps.market_data.selectors import (
    get_historical_prices_for_instrument,
    get_latest_quote_for_instrument,
)
from apps.market_data.serializers import HistoricalPriceSerializer, QuoteSerializer


def _parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


class InstrumentListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Instruments"],
        summary="Buscar y listar instrumentos paginados",
        parameters=[
            OpenApiParameter(name="country", type=str, required=False),
            OpenApiParameter(name="exchange", type=str, required=False),
            OpenApiParameter(name="type", type=str, required=False),
            OpenApiParameter(name="currency", type=str, required=False),
            OpenApiParameter(name="search", type=str, required=False),
            OpenApiParameter(name="ordering", type=str, required=False),
            OpenApiParameter(name="page", type=int, required=False),
        ],
        responses={200: InstrumentListSerializer(many=True)},
    )
    def get(self, request):
        search_q = (request.query_params.get("search") or "").strip()
        qs = search_instruments(
            country=request.query_params.get("country"),
            exchange=request.query_params.get("exchange"),
            instrument_type=request.query_params.get("type"),
            currency=request.query_params.get("currency"),
            search=search_q or None,
            ordering=request.query_params.get("ordering"),
        )
        if (
            search_q
            and len(search_q) >= 2
            and getattr(settings, "ENABLE_LIVE_DISCOVERY", False)
            and not qs.exists()
        ):
            discovered = discover_and_ingest_symbol(search_q)
            if discovered is not None:
                qs = search_instruments(
                    country=request.query_params.get("country"),
                    exchange=request.query_params.get("exchange"),
                    instrument_type=request.query_params.get("type"),
                    currency=request.query_params.get("currency"),
                    search=search_q,
                    ordering=request.query_params.get("ordering"),
                )
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = InstrumentListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)


class InstrumentDetailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Instruments"],
        summary="Obtener ficha de instrumento por UUID o slug SEO",
        responses={200: InstrumentDetailSerializer},
    )
    def get(self, request, id_or_slug: str):
        instrument = get_instrument_by_id_or_slug(id_or_slug)
        if instrument is None:
            return Response(
                {
                    "error": {
                        "code": "INSTRUMENT_NOT_FOUND",
                        "message": "Instrument not found.",
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(InstrumentDetailSerializer(instrument).data, status=status.HTTP_200_OK)


class InstrumentQuoteView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Instruments"],
        summary="Obtener última cotización Cache-First con fuente y frescura",
        responses={200: QuoteSerializer},
    )
    def get(self, request, id_or_slug: str):
        instrument = get_instrument_by_id_or_slug(id_or_slug)
        if instrument is None:
            return Response(
                {
                    "error": {
                        "code": "INSTRUMENT_NOT_FOUND",
                        "message": "Instrument not found.",
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        quote = get_latest_quote_for_instrument(instrument)
        if quote is None:
            return Response(
                {
                    "error": {
                        "code": "QUOTE_NOT_AVAILABLE",
                        "message": "No valid quote available for this instrument.",
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(QuoteSerializer(quote).data, status=status.HTTP_200_OK)


class InstrumentHistoryView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Instruments"],
        summary="Obtener serie histórica OHLCV del instrumento",
        parameters=[
            OpenApiParameter(
                name="interval",
                type=str,
                required=False,
                enum=[choice[0] for choice in HistoricalPrice.Interval.choices],
            ),
            OpenApiParameter(
                name="range",
                type=str,
                required=False,
                enum=["1D", "1W", "1M", "3M", "1Y", "5Y", "MAX"],
            ),
            OpenApiParameter(name="from", type=str, required=False),
            OpenApiParameter(name="to", type=str, required=False),
        ],
        responses={200: HistoricalPriceSerializer(many=True)},
    )
    def get(self, request, id_or_slug: str):
        instrument = get_instrument_by_id_or_slug(id_or_slug)
        if instrument is None:
            return Response(
                {
                    "error": {
                        "code": "INSTRUMENT_NOT_FOUND",
                        "message": "Instrument not found.",
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        interval = request.query_params.get("interval", HistoricalPrice.Interval.D1)
        valid_intervals = {choice[0] for choice in HistoricalPrice.Interval.choices}
        if interval not in valid_intervals:
            return Response(
                {
                    "error": {
                        "code": "INVALID_INTERVAL",
                        "message": f"Unsupported interval: {interval}",
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        prices = get_historical_prices_for_instrument(
            instrument,
            interval=interval,
            range_key=request.query_params.get("range"),
            date_from=_parse_iso_datetime(request.query_params.get("from")),
            date_to=_parse_iso_datetime(request.query_params.get("to")),
        )
        return Response(
            HistoricalPriceSerializer(prices, many=True).data,
            status=status.HTTP_200_OK,
        )


FUNDAMENTALS_APPLICABLE_TYPES = {"STOCK", "ETF", "REIT", "FUND"}


class InstrumentFundamentalsView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Instruments"],
        summary="Obtener métricas fundamentales según tipo de instrumento (N/D si no aplica)",
        responses={200: InstrumentFundamentalsSerializer},
    )
    def get(self, request, id_or_slug: str):
        instrument = get_instrument_by_id_or_slug(id_or_slug)
        if instrument is None:
            return Response(
                {
                    "error": {
                        "code": "INSTRUMENT_NOT_FOUND",
                        "message": "Instrument not found.",
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        applicable = instrument.instrument_type in FUNDAMENTALS_APPLICABLE_TYPES
        raw = (instrument.metadata or {}).get("fundamentals") or {}
        metrics = raw.get("metrics") if (applicable and isinstance(raw.get("metrics"), dict)) else {}

        payload = {
            "instrument_id": instrument.id,
            "slug": instrument.slug,
            "instrument_type": instrument.instrument_type,
            "currency": instrument.currency,
            "applicable": applicable,
            "source": raw.get("source") if applicable else None,
            "form_type": raw.get("form_type") if applicable else None,
            "period_end": raw.get("period_end") if applicable else None,
            "metrics": metrics,
        }
        return Response(
            InstrumentFundamentalsSerializer(payload).data,
            status=status.HTTP_200_OK,
        )
