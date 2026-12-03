from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.alerts import selectors, services
from apps.alerts.models import Favorite
from apps.alerts.serializers import (
    AlertCreateSerializer,
    AlertSerializer,
    AlertUpdateSerializer,
    FavoriteCreateSerializer,
    FavoriteSerializer,
)
from shared.permissions.owner import IsOwner


class FavoriteListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Favorites"],
        summary="Listar favoritos del usuario autenticado",
        parameters=[
            OpenApiParameter(
                name="object_type",
                type=str,
                required=False,
                enum=[c for c, _ in Favorite.ObjectType.choices],
            )
        ],
        responses={200: FavoriteSerializer(many=True)},
    )
    def get(self, request):
        object_type = request.query_params.get("object_type")
        if object_type and object_type not in Favorite.ObjectType.values:
            return Response(
                {
                    "error": {
                        "code": "INVALID_OBJECT_TYPE",
                        "message": "Invalid object_type filter.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        qs = selectors.list_favorites_for_user(user=request.user, object_type=object_type)
        return Response(FavoriteSerializer(qs, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Favorites"],
        summary="Agregar un recurso a favoritos (idempotente)",
        request=FavoriteCreateSerializer,
        responses={201: FavoriteSerializer, 200: FavoriteSerializer},
    )
    def post(self, request):
        serializer = FavoriteCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        favorite, created = services.create_favorite(
            user=request.user,
            **serializer.validated_data,
        )
        return Response(
            FavoriteSerializer(favorite).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class FavoriteDetailView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_object(self, request, pk):
        obj = selectors.get_favorite_for_user(user=request.user, favorite_id=pk)
        if obj is None:
            raise Http404
        self.check_object_permissions(request, obj)
        return obj

    @extend_schema(
        tags=["Favorites"],
        summary="Eliminar un favorito por ID",
        responses={204: None},
    )
    def delete(self, request, pk):
        obj = self._get_object(request, pk)
        services.delete_favorite(favorite=obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


class AlertListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Alerts"],
        summary="Listar alertas de precio y variación del usuario",
        parameters=[
            OpenApiParameter(name="is_active", type=bool, required=False),
        ],
        responses={200: AlertSerializer(many=True)},
    )
    def get(self, request):
        raw_active = request.query_params.get("is_active")
        is_active: bool | None = None
        if raw_active is not None:
            if raw_active.lower() in {"true", "1"}:
                is_active = True
            elif raw_active.lower() in {"false", "0"}:
                is_active = False
        qs = selectors.list_alerts_for_user(user=request.user, is_active=is_active)
        return Response(AlertSerializer(qs, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Alerts"],
        summary="Crear alerta de precio o variación porcentual",
        request=AlertCreateSerializer,
        responses={201: AlertSerializer},
    )
    def post(self, request):
        serializer = AlertCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        alert = services.create_alert(user=request.user, **serializer.validated_data)
        return Response(AlertSerializer(alert).data, status=status.HTTP_201_CREATED)


class AlertDetailView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_object(self, request, pk):
        obj = selectors.get_alert_for_user(user=request.user, alert_id=pk)
        if obj is None:
            raise Http404
        self.check_object_permissions(request, obj)
        return obj

    @extend_schema(
        tags=["Alerts"],
        summary="Consultar una alerta por ID",
        responses={200: AlertSerializer},
    )
    def get(self, request, pk):
        obj = self._get_object(request, pk)
        return Response(AlertSerializer(obj).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Alerts"],
        summary="Actualizar umbral, estado o frecuencia de una alerta",
        request=AlertUpdateSerializer,
        responses={200: AlertSerializer},
    )
    def patch(self, request, pk):
        obj = self._get_object(request, pk)
        serializer = AlertUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = services.update_alert(alert=obj, **serializer.validated_data)
        return Response(AlertSerializer(updated).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Alerts"],
        summary="Eliminar alerta por ID",
        responses={204: None},
    )
    def delete(self, request, pk):
        obj = self._get_object(request, pk)
        services.delete_alert(alert=obj)
        return Response(status=status.HTTP_204_NO_CONTENT)
