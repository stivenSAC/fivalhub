from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users import services
from apps.users.serializers import UserMeSerializer, UserMeUpdateSerializer
from shared.utils.cookies import set_csrf_cookie

PROFILE_FIELDS = {"bio", "country", "phone_number"}
PREFERENCE_FIELDS = {"preferred_language", "base_currency", "theme_mode", "display_density"}


class MeView(APIView):
    @extend_schema(
        tags=["Users"],
        summary="Obtener perfil y preferencias del usuario autenticado",
        responses={200: UserMeSerializer},
    )
    def get(self, request):
        response = Response(UserMeSerializer(request.user).data, status=status.HTTP_200_OK)
        set_csrf_cookie(response, request)
        return response

    @extend_schema(
        tags=["Users"],
        summary="Actualizar perfil y preferencias del usuario autenticado",
        request=UserMeUpdateSerializer,
        responses={200: UserMeSerializer},
    )
    def patch(self, request):
        serializer = UserMeUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        profile_fields = {k: v for k, v in data.items() if k in PROFILE_FIELDS}
        preference_fields = {k: v for k, v in data.items() if k in PREFERENCE_FIELDS}
        services.update_me(
            request.user,
            profile_fields=profile_fields,
            preference_fields=preference_fields,
        )
        return Response(UserMeSerializer(request.user).data, status=status.HTTP_200_OK)
