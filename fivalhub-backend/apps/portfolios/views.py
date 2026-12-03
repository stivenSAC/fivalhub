from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.portfolios import selectors, services
from apps.portfolios.exceptions import PortfolioDomainError
from apps.portfolios.models import Portfolio
from apps.portfolios.serializers import (
    PortfolioAllocationSerializer,
    PortfolioCreateSerializer,
    PortfolioPerformanceSerializer,
    PortfolioPositionSerializer,
    PortfolioSerializer,
    PortfolioTransactionCreateSerializer,
    PortfolioTransactionSerializer,
    PortfolioUpdateSerializer,
)
from shared.permissions.owner import IsOwner


def _client_meta(request) -> tuple[str | None, str]:
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    ip = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")
    ua = request.META.get("HTTP_USER_AGENT", "")
    return ip, ua


class _OwnerPortfolioMixin:
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_portfolio(self, request, pk) -> Portfolio:
        portfolio = selectors.get_portfolio_for_owner(owner=request.user, portfolio_id=pk)
        if portfolio is None:
            raise Http404
        self.check_object_permissions(request, portfolio)
        return portfolio


class PortfolioListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Portfolios"],
        summary="Listar portafolios del usuario autenticado (Virtual o Personal)",
        parameters=[
            OpenApiParameter(
                name="portfolio_type",
                type=str,
                required=False,
                enum=[choice for choice, _ in Portfolio.PortfolioType.choices],
                description="Filtrar estrictamente por VIRTUAL o PERSONAL",
            )
        ],
        responses={200: PortfolioSerializer(many=True)},
    )
    def get(self, request):
        portfolio_type = request.query_params.get("portfolio_type")
        if portfolio_type and portfolio_type not in Portfolio.PortfolioType.values:
            return Response(
                {
                    "error": {
                        "code": "INVALID_PORTFOLIO_TYPE",
                        "message": "Invalid portfolio_type filter.",
                        "details": {"portfolio_type": ["Must be VIRTUAL or PERSONAL."]},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        qs = selectors.list_portfolios_for_owner(
            owner=request.user,
            portfolio_type=portfolio_type,
        )
        return Response(PortfolioSerializer(qs, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Portfolios"],
        summary="Crear un portafolio virtual o personal",
        request=PortfolioCreateSerializer,
        responses={201: PortfolioSerializer},
    )
    def post(self, request):
        serializer = PortfolioCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ip, ua = _client_meta(request)
        portfolio = services.create_portfolio(
            owner=request.user,
            ip_address=ip,
            user_agent=ua,
            **serializer.validated_data,
        )
        return Response(PortfolioSerializer(portfolio).data, status=status.HTTP_201_CREATED)


class PortfolioDetailView(_OwnerPortfolioMixin, APIView):
    @extend_schema(
        tags=["Portfolios"],
        summary="Consultar detalle de un portafolio",
        responses={200: PortfolioSerializer},
    )
    def get(self, request, pk):
        portfolio = self._get_portfolio(request, pk)
        return Response(PortfolioSerializer(portfolio).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Portfolios"],
        summary="Actualizar metadatos o benchmark de un portafolio",
        request=PortfolioUpdateSerializer,
        responses={200: PortfolioSerializer},
    )
    def patch(self, request, pk):
        portfolio = self._get_portfolio(request, pk)
        serializer = PortfolioUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = services.update_portfolio(
            portfolio=portfolio,
            **serializer.validated_data,
        )
        return Response(PortfolioSerializer(updated).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Portfolios"],
        summary="Eliminar lógicamente un portafolio",
        responses={204: None},
    )
    def delete(self, request, pk):
        portfolio = self._get_portfolio(request, pk)
        ip, ua = _client_meta(request)
        services.soft_delete_portfolio(portfolio=portfolio, ip_address=ip, user_agent=ua)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PortfolioTransactionListCreateView(_OwnerPortfolioMixin, APIView):
    @extend_schema(
        tags=["Portfolios"],
        summary="Listar transacciones de un portafolio",
        responses={200: PortfolioTransactionSerializer(many=True)},
    )
    def get(self, request, pk):
        portfolio = self._get_portfolio(request, pk)
        qs = selectors.list_transactions_for_portfolio(portfolio=portfolio)
        return Response(
            PortfolioTransactionSerializer(qs, many=True).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Portfolios"],
        summary="Registrar operación en el portafolio y actualizar posiciones atómicamente",
        request=PortfolioTransactionCreateSerializer,
        responses={201: PortfolioTransactionSerializer},
    )
    def post(self, request, pk):
        portfolio = self._get_portfolio(request, pk)
        serializer = PortfolioTransactionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            tx = services.register_transaction(
                portfolio=portfolio,
                **serializer.validated_data,
            )
        except PortfolioDomainError as exc:
            return Response(
                {
                    "error": {
                        "code": exc.code,
                        "message": exc.message,
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            PortfolioTransactionSerializer(tx).data,
            status=status.HTTP_201_CREATED,
        )


class PortfolioPositionsView(_OwnerPortfolioMixin, APIView):
    @extend_schema(
        tags=["Portfolios"],
        summary="Consultar posiciones valoradas y costo promedio del portafolio",
        responses={200: PortfolioPositionSerializer(many=True)},
    )
    def get(self, request, pk):
        portfolio = self._get_portfolio(request, pk)
        positions = services.get_portfolio_positions(portfolio=portfolio)
        return Response(
            PortfolioPositionSerializer(positions, many=True).data,
            status=status.HTTP_200_OK,
        )


class PortfolioPerformanceView(_OwnerPortfolioMixin, APIView):
    @extend_schema(
        tags=["Portfolios"],
        summary="Consultar rendimiento realizado/no realizado y comparativa con benchmark",
        responses={200: PortfolioPerformanceSerializer},
    )
    def get(self, request, pk):
        portfolio = self._get_portfolio(request, pk)
        performance = services.get_portfolio_performance(portfolio=portfolio)
        return Response(
            PortfolioPerformanceSerializer(performance).data,
            status=status.HTTP_200_OK,
        )


class PortfolioAllocationView(_OwnerPortfolioMixin, APIView):
    @extend_schema(
        tags=["Portfolios"],
        summary="Consultar distribución del portafolio por activo, tipo y moneda",
        responses={200: PortfolioAllocationSerializer},
    )
    def get(self, request, pk):
        portfolio = self._get_portfolio(request, pk)
        allocation = services.get_portfolio_allocation(portfolio=portfolio)
        return Response(
            PortfolioAllocationSerializer(allocation).data,
            status=status.HTTP_200_OK,
        )
