from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.brokers import selectors
from apps.brokers.serializers import BrokerSerializer


class BrokerListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Brokers"],
        summary="Listar directorio de brokers por país, regulación y activos soportados",
        parameters=[
            OpenApiParameter(name="country", type=str, required=False, description="ISO-2 (ej. US, CO, ES)"),
            OpenApiParameter(name="regulator", type=str, required=False, description="Ej. SEC, FINRA, FCA, CNMV"),
            OpenApiParameter(name="asset_type", type=str, required=False, description="Ej. STOCK, ETF, CRYPTO"),
            OpenApiParameter(name="q", type=str, required=False),
        ],
        responses={200: BrokerSerializer(many=True)},
    )
    def get(self, request):
        brokers = selectors.list_brokers(
            country=request.query_params.get("country"),
            regulator=request.query_params.get("regulator"),
            asset_type=request.query_params.get("asset_type"),
            query=request.query_params.get("q"),
        )
        return Response(BrokerSerializer(brokers, many=True).data, status=status.HTTP_200_OK)


class BrokerDetailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Brokers"],
        summary="Consultar ficha detallada de un broker por slug",
        responses={200: BrokerSerializer},
    )
    def get(self, request, slug: str):
        broker = selectors.get_broker_by_slug(slug=slug)
        if broker is None:
            raise Http404
        return Response(BrokerSerializer(broker).data, status=status.HTTP_200_OK)
