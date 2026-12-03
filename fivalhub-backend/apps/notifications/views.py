from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications import selectors, services
from apps.notifications.serializers import (
    MarkAllReadResponseSerializer,
    NotificationSerializer,
    NotificationUpdateSerializer,
)
from shared.permissions.owner import IsOwner


class NotificationListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Notifications"],
        summary="Listar notificaciones del usuario autenticado",
        parameters=[
            OpenApiParameter(
                name="unread",
                type=bool,
                required=False,
                description="Si es true, retorna solo notificaciones no leídas",
            )
        ],
        responses={200: NotificationSerializer(many=True)},
    )
    def get(self, request):
        unread_param = request.query_params.get("unread", "").lower()
        unread_only = unread_param in {"1", "true", "yes"}
        qs = selectors.list_notifications_for_user(user=request.user, unread_only=unread_only)
        return Response(NotificationSerializer(qs, many=True).data, status=status.HTTP_200_OK)


class NotificationDetailView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_object(self, request, pk):
        obj = selectors.get_notification_for_user(user=request.user, notification_id=pk)
        if obj is None:
            raise Http404
        self.check_object_permissions(request, obj)
        return obj

    @extend_schema(
        tags=["Notifications"],
        summary="Marcar notificación como leída o no leída",
        request=NotificationUpdateSerializer,
        responses={200: NotificationSerializer},
    )
    def patch(self, request, pk):
        obj = self._get_object(request, pk)
        serializer = NotificationUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = services.set_notification_read(
            notification=obj, is_read=serializer.validated_data["is_read"]
        )
        return Response(NotificationSerializer(updated).data, status=status.HTTP_200_OK)


class NotificationMarkAllReadView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Notifications"],
        summary="Marcar todas las notificaciones del usuario como leídas",
        request=None,
        responses={200: MarkAllReadResponseSerializer},
    )
    def post(self, request):
        count = services.mark_all_notifications_read(user=request.user)
        return Response({"updated_count": count}, status=status.HTTP_200_OK)
