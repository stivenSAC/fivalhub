from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import FXRate
from apps.market_data.selectors import get_latest_quote_for_instrument
from apps.markets.selectors import list_active_exchanges, list_active_markets
from apps.markets.serializers import (
    ExchangeSerializer,
    MarketOverviewSerializer,
    MarketSerializer,
)


class MarketListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Markets"],
        summary="Listar mercados activos",
        responses={200: MarketSerializer(many=True)},
    )
    def get(self, request):
        markets = list_active_markets()
        return Response(MarketSerializer(markets, many=True).data, status=status.HTTP_200_OK)


class ExchangeListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Markets"],
        summary="Listar bolsas activas y códigos MIC",
        parameters=[
            OpenApiParameter(
                name="market",
                type=str,
                required=False,
                description="Filtrar por código de mercado (ej. US)",
            ),
        ],
        responses={200: ExchangeSerializer(many=True)},
    )
    def get(self, request):
        market_code = request.query_params.get("market")
        exchanges = list_active_exchanges(market_code=market_code)
        return Response(ExchangeSerializer(exchanges, many=True).data, status=status.HTTP_200_OK)


class MarketOverviewView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Markets"],
        summary="Resumen global de mercados, instrumentos destacados y divisas",
        responses={200: MarketOverviewSerializer},
    )
    def get(self, request):
        markets = list_active_markets()
        featured_qs = list(
            Instrument.objects.filter(
                status=Instrument.Status.ACTIVE,
                metadata__featured_rank__isnull=False,
            )
            .prefetch_related("identifiers")
            .order_by("metadata__featured_rank", "name")[:12]
        )
        if len(featured_qs) < 12:
            existing_ids = [inst.id for inst in featured_qs]
            remainder = list(
                Instrument.objects.filter(status=Instrument.Status.ACTIVE)
                .exclude(id__in=existing_ids)
                .prefetch_related("identifiers")
                .order_by("name")[: 12 - len(featured_qs)]
            )
            instruments = featured_qs + remainder
        else:
            instruments = featured_qs

        featured = []
        for inst in instruments:
            ticker_obj = next(
                (
                    ident
                    for ident in inst.identifiers.all()
                    if ident.identifier_type == InstrumentIdentifier.IdentifierType.TICKER
                ),
                None,
            )
            featured.append(
                {
                    "id": inst.id,
                    "name": inst.name,
                    "slug": inst.slug,
                    "instrument_type": inst.instrument_type,
                    "currency": inst.currency,
                    "ticker": ticker_obj.identifier_value if ticker_obj else None,
                    "latest_quote": get_latest_quote_for_instrument(inst),
                }
            )

        # Deduplicate latest FX rates by (base_currency, quote_currency)
        seen_pairs: set[tuple[str, str]] = set()
        fx_list = []
        for rate in FXRate.objects.select_related("provider").order_by("-timestamp")[:50]:
            pair = (rate.base_currency, rate.quote_currency)
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)
            fx_list.append(rate)
            if len(fx_list) >= 12:
                break

        payload = {
            "markets": markets,
            "featured_instruments": featured,
            "fx_rates": fx_list,
        }
        return Response(MarketOverviewSerializer(payload).data, status=status.HTTP_200_OK)
