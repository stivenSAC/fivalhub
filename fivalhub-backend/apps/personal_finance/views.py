from datetime import date

from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.personal_finance import selectors, services
from apps.personal_finance.models import FinanceCategory, PersonalTransaction
from apps.personal_finance.serializers import (
    BudgetCreateSerializer,
    BudgetSerializer,
    FinanceCategoryCreateSerializer,
    FinanceCategorySerializer,
    FinanceSummarySerializer,
    FinancialAccountCreateSerializer,
    FinancialAccountSerializer,
    FinancialAccountUpdateSerializer,
    PersonalTransactionCreateSerializer,
    PersonalTransactionSerializer,
    SavingsGoalCreateSerializer,
    SavingsGoalSerializer,
    SavingsGoalUpdateSerializer,
)
from shared.permissions.owner import IsOwner


class FinanceSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Personal Finance"],
        summary="Obtener resumen de flujo de caja y patrimonio neto",
        parameters=[
            OpenApiParameter(name="start_date", type=str, required=False, description="YYYY-MM-DD"),
            OpenApiParameter(name="end_date", type=str, required=False, description="YYYY-MM-DD"),
        ],
        responses={200: FinanceSummarySerializer},
    )
    def get(self, request):
        start_raw = request.query_params.get("start_date")
        end_raw = request.query_params.get("end_date")
        try:
            start_d = date.fromisoformat(start_raw) if start_raw else None
            end_d = date.fromisoformat(end_raw) if end_raw else None
        except ValueError:
            return Response(
                {
                    "error": {
                        "code": "INVALID_DATE",
                        "message": "Dates must be ISO format YYYY-MM-DD.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        pref = getattr(request.user, "preference", None)
        base_ccy = pref.base_currency if pref else "USD"
        summary = services.get_finance_summary(
            owner=request.user,
            base_currency=base_ccy,
            start_date=start_d,
            end_date=end_d,
        )
        return Response(FinanceSummarySerializer(summary).data, status=status.HTTP_200_OK)


class FinancialAccountListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Personal Finance"],
        summary="Listar cuentas financieras del usuario",
        responses={200: FinancialAccountSerializer(many=True)},
    )
    def get(self, request):
        qs = selectors.list_accounts_for_owner(owner=request.user)
        return Response(FinancialAccountSerializer(qs, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Personal Finance"],
        summary="Crear cuenta financiera",
        request=FinancialAccountCreateSerializer,
        responses={201: FinancialAccountSerializer},
    )
    def post(self, request):
        serializer = FinancialAccountCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        account = services.create_account(owner=request.user, **serializer.validated_data)
        return Response(FinancialAccountSerializer(account).data, status=status.HTTP_201_CREATED)


class FinancialAccountDetailView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_object(self, request, pk):
        obj = selectors.get_account_for_owner(owner=request.user, account_id=pk)
        if obj is None:
            raise Http404
        self.check_object_permissions(request, obj)
        return obj

    @extend_schema(
        tags=["Personal Finance"],
        summary="Consultar cuenta financiera por ID",
        responses={200: FinancialAccountSerializer},
    )
    def get(self, request, pk):
        obj = self._get_object(request, pk)
        return Response(FinancialAccountSerializer(obj).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Personal Finance"],
        summary="Actualizar cuenta financiera",
        request=FinancialAccountUpdateSerializer,
        responses={200: FinancialAccountSerializer},
    )
    def patch(self, request, pk):
        obj = self._get_object(request, pk)
        serializer = FinancialAccountUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = services.update_account(account=obj, **serializer.validated_data)
        return Response(FinancialAccountSerializer(updated).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Personal Finance"],
        summary="Desactivar cuenta financiera",
        responses={204: None},
    )
    def delete(self, request, pk):
        obj = self._get_object(request, pk)
        services.soft_delete_account(account=obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


class FinanceCategoryListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Personal Finance"],
        summary="Listar categorías del sistema y personalizadas del usuario",
        parameters=[
            OpenApiParameter(
                name="category_type",
                type=str,
                required=False,
                enum=[c for c, _ in FinanceCategory.CategoryType.choices],
            )
        ],
        responses={200: FinanceCategorySerializer(many=True)},
    )
    def get(self, request):
        cat_type = request.query_params.get("category_type")
        if cat_type and cat_type not in FinanceCategory.CategoryType.values:
            return Response(
                {"error": {"code": "INVALID_CATEGORY_TYPE", "message": "Invalid category_type.", "details": {}}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        qs = selectors.list_categories_for_owner(owner=request.user, category_type=cat_type)
        return Response(FinanceCategorySerializer(qs, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Personal Finance"],
        summary="Crear categoría personalizada de ingresos o gastos",
        request=FinanceCategoryCreateSerializer,
        responses={201: FinanceCategorySerializer},
    )
    def post(self, request):
        serializer = FinanceCategoryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cat = services.create_category(owner=request.user, **serializer.validated_data)
        return Response(FinanceCategorySerializer(cat).data, status=status.HTTP_201_CREATED)


class PersonalTransactionListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Personal Finance"],
        summary="Listar movimientos personales (INCOME, EXPENSE, TRANSFER)",
        parameters=[
            OpenApiParameter(
                name="transaction_type",
                type=str,
                required=False,
                enum=[t for t, _ in PersonalTransaction.TransactionType.choices],
            )
        ],
        responses={200: PersonalTransactionSerializer(many=True)},
    )
    def get(self, request):
        tx_type = request.query_params.get("transaction_type")
        if tx_type and tx_type not in PersonalTransaction.TransactionType.values:
            return Response(
                {"error": {"code": "INVALID_TX_TYPE", "message": "Invalid transaction_type.", "details": {}}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        qs = selectors.list_transactions_for_owner(owner=request.user, transaction_type=tx_type)
        return Response(
            PersonalTransactionSerializer(qs, many=True).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Personal Finance"],
        summary="Registrar movimiento en libro unificado",
        request=PersonalTransactionCreateSerializer,
        responses={201: PersonalTransactionSerializer},
    )
    def post(self, request):
        serializer = PersonalTransactionCreateSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        tx = services.create_transaction(owner=request.user, **serializer.validated_data)
        return Response(
            PersonalTransactionSerializer(tx).data,
            status=status.HTTP_201_CREATED,
        )


class PersonalTransactionDetailView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_object(self, request, pk):
        obj = selectors.get_transaction_for_owner(owner=request.user, tx_id=pk)
        if obj is None:
            raise Http404
        self.check_object_permissions(request, obj)
        return obj

    @extend_schema(
        tags=["Personal Finance"],
        summary="Eliminar movimiento personal",
        responses={204: None},
    )
    def delete(self, request, pk):
        obj = self._get_object(request, pk)
        services.delete_transaction(tx=obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


class BudgetListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Personal Finance"],
        summary="Listar presupuestos con progreso calculado",
        responses={200: BudgetSerializer(many=True)},
    )
    def get(self, request):
        qs = selectors.list_budgets_for_owner(owner=request.user)
        return Response(BudgetSerializer(qs, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Personal Finance"],
        summary="Crear presupuesto por categoría y periodo",
        request=BudgetCreateSerializer,
        responses={201: BudgetSerializer},
    )
    def post(self, request):
        serializer = BudgetCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        budget = services.create_budget(owner=request.user, **serializer.validated_data)
        return Response(BudgetSerializer(budget).data, status=status.HTTP_201_CREATED)


class BudgetDetailView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_object(self, request, pk):
        obj = selectors.get_budget_for_owner(owner=request.user, budget_id=pk)
        if obj is None:
            raise Http404
        self.check_object_permissions(request, obj)
        return obj

    @extend_schema(
        tags=["Personal Finance"],
        summary="Eliminar presupuesto",
        responses={204: None},
    )
    def delete(self, request, pk):
        obj = self._get_object(request, pk)
        services.delete_budget(budget=obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SavingsGoalListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Personal Finance"],
        summary="Listar metas de ahorro del usuario",
        responses={200: SavingsGoalSerializer(many=True)},
    )
    def get(self, request):
        qs = selectors.list_goals_for_owner(owner=request.user)
        return Response(SavingsGoalSerializer(qs, many=True).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Personal Finance"],
        summary="Crear meta de ahorro",
        request=SavingsGoalCreateSerializer,
        responses={201: SavingsGoalSerializer},
    )
    def post(self, request):
        serializer = SavingsGoalCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        goal = services.create_goal(owner=request.user, **serializer.validated_data)
        return Response(SavingsGoalSerializer(goal).data, status=status.HTTP_201_CREATED)


class SavingsGoalDetailView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def _get_object(self, request, pk):
        obj = selectors.get_goal_for_owner(owner=request.user, goal_id=pk)
        if obj is None:
            raise Http404
        self.check_object_permissions(request, obj)
        return obj

    @extend_schema(
        tags=["Personal Finance"],
        summary="Actualizar progreso o estado de una meta de ahorro",
        request=SavingsGoalUpdateSerializer,
        responses={200: SavingsGoalSerializer},
    )
    def patch(self, request, pk):
        obj = self._get_object(request, pk)
        serializer = SavingsGoalUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = services.update_goal(goal=obj, **serializer.validated_data)
        return Response(SavingsGoalSerializer(updated).data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=["Personal Finance"],
        summary="Eliminar meta de ahorro",
        responses={204: None},
    )
    def delete(self, request, pk):
        obj = self._get_object(request, pk)
        services.delete_goal(goal=obj)
        return Response(status=status.HTTP_204_NO_CONTENT)
