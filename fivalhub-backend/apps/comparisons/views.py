from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.comparisons.serializers import (
    InstrumentComparisonRequestSerializer,
    InstrumentComparisonResponseSerializer,
)
from apps.comparisons.services import ComparisonError, compare_instruments


class InstrumentComparisonView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Comparisons"],
        summary="Comparar 2 a 5 instrumentos con serie normalizada base 100",
        request=InstrumentComparisonRequestSerializer,
        responses={200: InstrumentComparisonResponseSerializer},
    )
    def post(self, request):
        serializer = InstrumentComparisonRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = compare_instruments(
                identifiers=serializer.validated_data["instruments"],
                range_key=serializer.validated_data["range"],
            )
        except ComparisonError as exc:
            return Response(
                {"error": {"code": exc.code, "message": exc.message}},
                status=exc.status_code,
            )
        return Response(
            InstrumentComparisonResponseSerializer(result).data,
            status=status.HTTP_200_OK,
        )
