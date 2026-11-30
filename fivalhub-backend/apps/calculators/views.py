from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.calculators import services
from apps.calculators.serializers import (
    CompoundInterestRequestSerializer,
    CompoundInterestResponseSerializer,
    DCARequestSerializer,
    DCAResponseSerializer,
    DividendRequestSerializer,
    DividendResponseSerializer,
    InflationRequestSerializer,
    InflationResponseSerializer,
    InvestmentReturnRequestSerializer,
    InvestmentReturnResponseSerializer,
    LoanRequestSerializer,
    LoanResponseSerializer,
)


class CompoundInterestView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular interés compuesto determinista",
        request=CompoundInterestRequestSerializer,
        responses={200: CompoundInterestResponseSerializer},
    )
    def post(self, request):
        serializer = CompoundInterestRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_compound_interest(**serializer.validated_data)
        return Response(
            CompoundInterestResponseSerializer(result).data,
            status=status.HTTP_200_OK,
        )


class LoanAmortizationView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular amortización de préstamo",
        request=LoanRequestSerializer,
        responses={200: LoanResponseSerializer},
    )
    def post(self, request):
        serializer = LoanRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_loan_amortization(**serializer.validated_data)
        return Response(LoanResponseSerializer(result).data, status=status.HTTP_200_OK)


class InvestmentReturnView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular rentabilidad, ROI y CAGR",
        request=InvestmentReturnRequestSerializer,
        responses={200: InvestmentReturnResponseSerializer},
    )
    def post(self, request):
        serializer = InvestmentReturnRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_investment_return(**serializer.validated_data)
        return Response(
            InvestmentReturnResponseSerializer(result).data,
            status=status.HTTP_200_OK,
        )


class InflationView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular impacto de inflación y poder adquisitivo",
        request=InflationRequestSerializer,
        responses={200: InflationResponseSerializer},
    )
    def post(self, request):
        serializer = InflationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_inflation(**serializer.validated_data)
        return Response(InflationResponseSerializer(result).data, status=status.HTTP_200_OK)


class DividendProjectionView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular proyección de dividendos y Yield on Cost",
        request=DividendRequestSerializer,
        responses={200: DividendResponseSerializer},
    )
    def post(self, request):
        serializer = DividendRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_dividend_projection(**serializer.validated_data)
        return Response(DividendResponseSerializer(result).data, status=status.HTTP_200_OK)


class DCASimulationView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Simular Dollar-Cost Averaging (DCA)",
        request=DCARequestSerializer,
        responses={200: DCAResponseSerializer},
    )
    def post(self, request):
        serializer = DCARequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_dca(**serializer.validated_data)
        return Response(DCAResponseSerializer(result).data, status=status.HTTP_200_OK)
