from decimal import Decimal

from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.calculators import selectors, services
from apps.calculators.models import SavedCalculation
from apps.calculators.serializers import (
    BreakEvenRequestSerializer,
    BreakEvenResponseSerializer,
    CompoundInterestRequestSerializer,
    CompoundInterestResponseSerializer,
    CurrencyConversionRequestSerializer,
    CurrencyConversionResponseSerializer,
    DCARequestSerializer,
    DCAResponseSerializer,
    DividendRequestSerializer,
    DividendResponseSerializer,
    EmergencyFundRequestSerializer,
    EmergencyFundResponseSerializer,
    InflationRequestSerializer,
    InflationResponseSerializer,
    InvestmentReturnRequestSerializer,
    InvestmentReturnResponseSerializer,
    LoanRequestSerializer,
    LoanResponseSerializer,
    MortgageRequestSerializer,
    MortgageResponseSerializer,
    PositionSizeRequestSerializer,
    PositionSizeResponseSerializer,
    RealReturnRequestSerializer,
    RealReturnResponseSerializer,
    RetirementRequestSerializer,
    RetirementResponseSerializer,
    SavedCalculationCreateSerializer,
    SavedCalculationSerializer,
    SavingsGoalRequestSerializer,
    SavingsGoalResponseSerializer,
)
from apps.calculators.views_extended import EXTENDED_CALCULATOR_REGISTRY
from shared.permissions.owner import IsOwner

CALCULATOR_REGISTRY = {
    SavedCalculation.CalculatorType.COMPOUND_INTEREST: (
        CompoundInterestRequestSerializer,
        services.calculate_compound_interest,
        CompoundInterestResponseSerializer,
    ),
    SavedCalculation.CalculatorType.LOAN: (
        LoanRequestSerializer,
        services.calculate_loan_amortization,
        LoanResponseSerializer,
    ),
    SavedCalculation.CalculatorType.INVESTMENT_RETURN: (
        InvestmentReturnRequestSerializer,
        services.calculate_investment_return,
        InvestmentReturnResponseSerializer,
    ),
    SavedCalculation.CalculatorType.INFLATION: (
        InflationRequestSerializer,
        services.calculate_inflation,
        InflationResponseSerializer,
    ),
    SavedCalculation.CalculatorType.DIVIDEND: (
        DividendRequestSerializer,
        services.calculate_dividend_projection,
        DividendResponseSerializer,
    ),
    SavedCalculation.CalculatorType.DCA: (
        DCARequestSerializer,
        services.calculate_dca,
        DCAResponseSerializer,
    ),
    SavedCalculation.CalculatorType.MORTGAGE: (
        MortgageRequestSerializer,
        services.calculate_mortgage,
        MortgageResponseSerializer,
    ),
    SavedCalculation.CalculatorType.RETIREMENT: (
        RetirementRequestSerializer,
        services.calculate_retirement,
        RetirementResponseSerializer,
    ),
    SavedCalculation.CalculatorType.SAVINGS_GOAL: (
        SavingsGoalRequestSerializer,
        services.calculate_savings_goal,
        SavingsGoalResponseSerializer,
    ),
    SavedCalculation.CalculatorType.EMERGENCY_FUND: (
        EmergencyFundRequestSerializer,
        services.calculate_emergency_fund,
        EmergencyFundResponseSerializer,
    ),
    SavedCalculation.CalculatorType.CURRENCY_CONVERSION: (
        CurrencyConversionRequestSerializer,
        services.calculate_currency_conversion,
        CurrencyConversionResponseSerializer,
    ),
    SavedCalculation.CalculatorType.BREAK_EVEN: (
        BreakEvenRequestSerializer,
        services.calculate_break_even,
        BreakEvenResponseSerializer,
    ),
    SavedCalculation.CalculatorType.POSITION_SIZE: (
        PositionSizeRequestSerializer,
        services.calculate_position_size,
        PositionSizeResponseSerializer,
    ),
    SavedCalculation.CalculatorType.REAL_RETURN: (
        RealReturnRequestSerializer,
        services.calculate_real_return,
        RealReturnResponseSerializer,
    ),
    **EXTENDED_CALCULATOR_REGISTRY,
}


def _to_json_safe(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {k: _to_json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_json_safe(item) for item in value]
    return value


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


class MortgageView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular hipoteca con impuestos, seguro y HOA",
        request=MortgageRequestSerializer,
        responses={200: MortgageResponseSerializer},
    )
    def post(self, request):
        serializer = MortgageRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_mortgage(**serializer.validated_data)
        return Response(MortgageResponseSerializer(result).data, status=status.HTTP_200_OK)


class RetirementView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular proyección de jubilación y meta FIRE",
        request=RetirementRequestSerializer,
        responses={200: RetirementResponseSerializer},
    )
    def post(self, request):
        serializer = RetirementRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_retirement(**serializer.validated_data)
        return Response(RetirementResponseSerializer(result).data, status=status.HTTP_200_OK)


class SavingsGoalView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular aporte mensual requerido para meta de ahorro",
        request=SavingsGoalRequestSerializer,
        responses={200: SavingsGoalResponseSerializer},
    )
    def post(self, request):
        serializer = SavingsGoalRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_savings_goal(**serializer.validated_data)
        return Response(SavingsGoalResponseSerializer(result).data, status=status.HTTP_200_OK)


class EmergencyFundView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular tamaño y progreso de fondo de emergencia",
        request=EmergencyFundRequestSerializer,
        responses={200: EmergencyFundResponseSerializer},
    )
    def post(self, request):
        serializer = EmergencyFundRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_emergency_fund(**serializer.validated_data)
        return Response(EmergencyFundResponseSerializer(result).data, status=status.HTTP_200_OK)


class CurrencyConversionView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular conversión de divisas con comisiones y tipo efectivo",
        request=CurrencyConversionRequestSerializer,
        responses={200: CurrencyConversionResponseSerializer},
    )
    def post(self, request):
        serializer = CurrencyConversionRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_currency_conversion(**serializer.validated_data)
        return Response(
            CurrencyConversionResponseSerializer(result).data,
            status=status.HTTP_200_OK,
        )


class BreakEvenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular punto de equilibrio en unidades e ingresos",
        request=BreakEvenRequestSerializer,
        responses={200: BreakEvenResponseSerializer},
    )
    def post(self, request):
        serializer = BreakEvenRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_break_even(**serializer.validated_data)
        return Response(BreakEvenResponseSerializer(result).data, status=status.HTTP_200_OK)


class PositionSizeView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular tamaño de posición y relación riesgo/beneficio",
        request=PositionSizeRequestSerializer,
        responses={200: PositionSizeResponseSerializer},
    )
    def post(self, request):
        serializer = PositionSizeRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_position_size(**serializer.validated_data)
        return Response(PositionSizeResponseSerializer(result).data, status=status.HTTP_200_OK)


class RealReturnView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Calculators"],
        summary="Calcular rendimiento real ajustado por inflación e impuestos (Fisher)",
        request=RealReturnRequestSerializer,
        responses={200: RealReturnResponseSerializer},
    )
    def post(self, request):
        serializer = RealReturnRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = services.calculate_real_return(**serializer.validated_data)
        return Response(RealReturnResponseSerializer(result).data, status=status.HTTP_200_OK)


class SavedCalculationListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Calculators"],
        summary="Listar simulaciones guardadas del usuario autenticado",
        parameters=[
            OpenApiParameter(
                name="calculator_type",
                type=str,
                required=False,
                enum=[choice for choice, _ in SavedCalculation.CalculatorType.choices],
                description="Filtrar por tipo de calculadora",
            )
        ],
        responses={200: SavedCalculationSerializer(many=True)},
    )
    def get(self, request):
        calculator_type = request.query_params.get("calculator_type")
        if calculator_type and calculator_type not in SavedCalculation.CalculatorType.values:
            return Response(
                {
                    "error": {
                        "code": "INVALID_CALCULATOR_TYPE",
                        "message": "Invalid calculator_type filter.",
                        "details": {"calculator_type": ["Unsupported calculator type."]},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        queryset = selectors.list_saved_calculations_for_user(
            user=request.user,
            calculator_type=calculator_type,
        )
        return Response(
            SavedCalculationSerializer(queryset, many=True).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Calculators"],
        summary="Guardar una simulación determinista en la cuenta del usuario",
        request=SavedCalculationCreateSerializer,
        responses={201: SavedCalculationSerializer},
    )
    def post(self, request):
        outer = SavedCalculationCreateSerializer(data=request.data)
        outer.is_valid(raise_exception=True)

        calculator_type = outer.validated_data["calculator_type"]
        title = outer.validated_data["title"]
        raw_inputs = outer.validated_data["input_parameters"]

        req_cls, service_fn, res_cls = CALCULATOR_REGISTRY[calculator_type]
        calc_input = req_cls(data=raw_inputs)
        calc_input.is_valid(raise_exception=True)

        computed_raw = service_fn(**calc_input.validated_data)
        computed_serialized = res_cls(computed_raw).data

        saved = services.create_saved_calculation(
            user=request.user,
            calculator_type=calculator_type,
            title=title,
            input_parameters=_to_json_safe(calc_input.validated_data),
            result=dict(computed_serialized),
        )
        return Response(
            SavedCalculationSerializer(saved).data,
            status=status.HTTP_201_CREATED,
        )


class SavedCalculationDetailView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_object(self, request, pk):
        obj = selectors.get_saved_calculation_for_user(user=request.user, calculation_id=pk)
        if obj is None:
            raise Http404
        self.check_object_permissions(request, obj)
        return obj

    @extend_schema(
        tags=["Calculators"],
        summary="Consultar una simulación guardada por ID",
        responses={200: SavedCalculationSerializer},
    )
    def get(self, request, pk):
        obj = self._get_object(request, pk)
        return Response(SavedCalculationSerializer(obj).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Calculators"],
        summary="Eliminar una simulación guardada por ID",
        responses={204: None},
    )
    def delete(self, request, pk):
        obj = self._get_object(request, pk)
        services.delete_saved_calculation(calculation=obj)
        return Response(status=status.HTTP_204_NO_CONTENT)
