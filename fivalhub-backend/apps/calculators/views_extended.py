from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.calculators import serializers_extended as ser
from apps.calculators import services_extended as svc
from apps.calculators.models import SavedCalculation


class _BasePublicCalculatorView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    request_serializer_class = None
    response_serializer_class = None
    service_fn = None

    def post(self, request):
        req_ser = self.request_serializer_class(data=request.data)
        req_ser.is_valid(raise_exception=True)
        result = self.service_fn(**req_ser.validated_data)
        return Response(self.response_serializer_class(result).data, status=status.HTTP_200_OK)


class RuleOf72View(_BasePublicCalculatorView):
    request_serializer_class = ser.RuleOf72RequestSerializer
    response_serializer_class = ser.RuleOf72ResponseSerializer
    service_fn = staticmethod(svc.calculate_rule_of_72)

    @extend_schema(tags=["Calculators"], summary="Regla del 72 y tiempo exacto para duplicar capital", request=ser.RuleOf72RequestSerializer, responses={200: ser.RuleOf72ResponseSerializer})
    def post(self, request):
        return super().post(request)


class CDFixedDepositView(_BasePublicCalculatorView):
    request_serializer_class = ser.CDFixedDepositRequestSerializer
    response_serializer_class = ser.CDFixedDepositResponseSerializer
    service_fn = staticmethod(svc.calculate_cd_fixed_deposit)

    @extend_schema(tags=["Calculators"], summary="Simulador de CDT y depósito a plazo fijo", request=ser.CDFixedDepositRequestSerializer, responses={200: ser.CDFixedDepositResponseSerializer})
    def post(self, request):
        return super().post(request)


class PortfolioRebalanceView(_BasePublicCalculatorView):
    request_serializer_class = ser.PortfolioRebalanceRequestSerializer
    response_serializer_class = ser.PortfolioRebalanceResponseSerializer
    service_fn = staticmethod(svc.calculate_portfolio_rebalance)

    @extend_schema(tags=["Calculators"], summary="Rebalanceo de portafolio por pesos objetivo", request=ser.PortfolioRebalanceRequestSerializer, responses={200: ser.PortfolioRebalanceResponseSerializer})
    def post(self, request):
        return super().post(request)


class CreditCardPayoffView(_BasePublicCalculatorView):
    request_serializer_class = ser.CreditCardPayoffRequestSerializer
    response_serializer_class = ser.CreditCardPayoffResponseSerializer
    service_fn = staticmethod(svc.calculate_credit_card_payoff)

    @extend_schema(tags=["Calculators"], summary="Pago y amortización de tarjeta de crédito", request=ser.CreditCardPayoffRequestSerializer, responses={200: ser.CreditCardPayoffResponseSerializer})
    def post(self, request):
        return super().post(request)


class AutoLoanView(_BasePublicCalculatorView):
    request_serializer_class = ser.AutoLoanRequestSerializer
    response_serializer_class = ser.AutoLoanResponseSerializer
    service_fn = staticmethod(svc.calculate_auto_loan)

    @extend_schema(tags=["Calculators"], summary="Simulador de crédito vehicular / auto loan", request=ser.AutoLoanRequestSerializer, responses={200: ser.AutoLoanResponseSerializer})
    def post(self, request):
        return super().post(request)


class DebtPayoffView(_BasePublicCalculatorView):
    request_serializer_class = ser.DebtPayoffRequestSerializer
    response_serializer_class = ser.DebtPayoffResponseSerializer
    service_fn = staticmethod(svc.calculate_debt_payoff)

    @extend_schema(tags=["Calculators"], summary="Estrategia de pago de deudas (Avalancha vs Bola de Nieve)", request=ser.DebtPayoffRequestSerializer, responses={200: ser.DebtPayoffResponseSerializer})
    def post(self, request):
        return super().post(request)


class EARAPRConverterView(_BasePublicCalculatorView):
    request_serializer_class = ser.EARAPRConverterRequestSerializer
    response_serializer_class = ser.EARAPRConverterResponseSerializer
    service_fn = staticmethod(svc.calculate_ear_apr_converter)

    @extend_schema(tags=["Calculators"], summary="Conversor de tasas Efectivo Anual (EA) / Nominal (APR) / Periódica", request=ser.EARAPRConverterRequestSerializer, responses={200: ser.EARAPRConverterResponseSerializer})
    def post(self, request):
        return super().post(request)


class LoanComparisonView(_BasePublicCalculatorView):
    request_serializer_class = ser.LoanComparisonRequestSerializer
    response_serializer_class = ser.LoanComparisonResponseSerializer
    service_fn = staticmethod(svc.calculate_loan_comparison)

    @extend_schema(tags=["Calculators"], summary="Comparador de dos ofertas de préstamo", request=ser.LoanComparisonRequestSerializer, responses={200: ser.LoanComparisonResponseSerializer})
    def post(self, request):
        return super().post(request)


class RentalYieldView(_BasePublicCalculatorView):
    request_serializer_class = ser.RentalYieldRequestSerializer
    response_serializer_class = ser.RentalYieldResponseSerializer
    service_fn = staticmethod(svc.calculate_rental_yield)

    @extend_schema(tags=["Calculators"], summary="Rentabilidad de alquiler, Cap Rate y Cash-on-Cash", request=ser.RentalYieldRequestSerializer, responses={200: ser.RentalYieldResponseSerializer})
    def post(self, request):
        return super().post(request)


class RentVsBuyView(_BasePublicCalculatorView):
    request_serializer_class = ser.RentVsBuyRequestSerializer
    response_serializer_class = ser.RentVsBuyResponseSerializer
    service_fn = staticmethod(svc.calculate_rent_vs_buy)

    @extend_schema(tags=["Calculators"], summary="Simulador comprar vs. alquilar vivienda", request=ser.RentVsBuyRequestSerializer, responses={200: ser.RentVsBuyResponseSerializer})
    def post(self, request):
        return super().post(request)


class MortgageRefinanceView(_BasePublicCalculatorView):
    request_serializer_class = ser.MortgageRefinanceRequestSerializer
    response_serializer_class = ser.MortgageRefinanceResponseSerializer
    service_fn = staticmethod(svc.calculate_mortgage_refinance)

    @extend_schema(tags=["Calculators"], summary="Punto de equilibrio de refinanciación hipotecaria", request=ser.MortgageRefinanceRequestSerializer, responses={200: ser.MortgageRefinanceResponseSerializer})
    def post(self, request):
        return super().post(request)


class Budget503020View(_BasePublicCalculatorView):
    request_serializer_class = ser.Budget503020RequestSerializer
    response_serializer_class = ser.Budget503020ResponseSerializer
    service_fn = staticmethod(svc.calculate_budget_50_30_20)

    @extend_schema(tags=["Calculators"], summary="Calculadora de presupuesto 50/30/20", request=ser.Budget503020RequestSerializer, responses={200: ser.Budget503020ResponseSerializer})
    def post(self, request):
        return super().post(request)


class NetWorthView(_BasePublicCalculatorView):
    request_serializer_class = ser.NetWorthRequestSerializer
    response_serializer_class = ser.NetWorthResponseSerializer
    service_fn = staticmethod(svc.calculate_net_worth)

    @extend_schema(tags=["Calculators"], summary="Calculadora de patrimonio neto y ratio deuda/activos", request=ser.NetWorthRequestSerializer, responses={200: ser.NetWorthResponseSerializer})
    def post(self, request):
        return super().post(request)


class FIRENumberView(_BasePublicCalculatorView):
    request_serializer_class = ser.FIRENumberRequestSerializer
    response_serializer_class = ser.FIRENumberResponseSerializer
    service_fn = staticmethod(svc.calculate_fire_number)

    @extend_schema(tags=["Calculators"], summary="Número FIRE (Lean/Standard/Fat) y años a libertad financiera", request=ser.FIRENumberRequestSerializer, responses={200: ser.FIRENumberResponseSerializer})
    def post(self, request):
        return super().post(request)


class CryptoProfitView(_BasePublicCalculatorView):
    request_serializer_class = ser.CryptoProfitRequestSerializer
    response_serializer_class = ser.CryptoProfitResponseSerializer
    service_fn = staticmethod(svc.calculate_crypto_profit)

    @extend_schema(tags=["Calculators"], summary="Calculadora de ganancias, comisiones y break-even cripto", request=ser.CryptoProfitRequestSerializer, responses={200: ser.CryptoProfitResponseSerializer})
    def post(self, request):
        return super().post(request)


class StockAveragePriceView(_BasePublicCalculatorView):
    request_serializer_class = ser.StockAveragePriceRequestSerializer
    response_serializer_class = ser.StockAveragePriceResponseSerializer
    service_fn = staticmethod(svc.calculate_stock_average_price)

    @extend_schema(tags=["Calculators"], summary="Precio promedio ponderado de acciones por lotes", request=ser.StockAveragePriceRequestSerializer, responses={200: ser.StockAveragePriceResponseSerializer})
    def post(self, request):
        return super().post(request)


class RiskOfRuinView(_BasePublicCalculatorView):
    request_serializer_class = ser.RiskOfRuinRequestSerializer
    response_serializer_class = ser.RiskOfRuinResponseSerializer
    service_fn = staticmethod(svc.calculate_risk_of_ruin)

    @extend_schema(tags=["Calculators"], summary="Esperanza matemática, Profit Factor y criterio de Kelly", request=ser.RiskOfRuinRequestSerializer, responses={200: ser.RiskOfRuinResponseSerializer})
    def post(self, request):
        return super().post(request)


class ProfitMarginView(_BasePublicCalculatorView):
    request_serializer_class = ser.ProfitMarginRequestSerializer
    response_serializer_class = ser.ProfitMarginResponseSerializer
    service_fn = staticmethod(svc.calculate_profit_margin)

    @extend_schema(tags=["Calculators"], summary="Margen de ganancia bruto/neto y markup", request=ser.ProfitMarginRequestSerializer, responses={200: ser.ProfitMarginResponseSerializer})
    def post(self, request):
        return super().post(request)


class VATTaxView(_BasePublicCalculatorView):
    request_serializer_class = ser.VATTaxRequestSerializer
    response_serializer_class = ser.VATTaxResponseSerializer
    service_fn = staticmethod(svc.calculate_vat_tax)

    @extend_schema(tags=["Calculators"], summary="Calculadora de IVA / impuesto sobre ventas", request=ser.VATTaxRequestSerializer, responses={200: ser.VATTaxResponseSerializer})
    def post(self, request):
        return super().post(request)


class CapitalGainsTaxView(_BasePublicCalculatorView):
    request_serializer_class = ser.CapitalGainsTaxRequestSerializer
    response_serializer_class = ser.CapitalGainsTaxResponseSerializer
    service_fn = staticmethod(svc.calculate_capital_gains_tax)

    @extend_schema(tags=["Calculators"], summary="Impuesto sobre ganancias de capital y ROI neto", request=ser.CapitalGainsTaxRequestSerializer, responses={200: ser.CapitalGainsTaxResponseSerializer})
    def post(self, request):
        return super().post(request)


class HourlySalaryView(_BasePublicCalculatorView):
    request_serializer_class = ser.HourlySalaryRequestSerializer
    response_serializer_class = ser.HourlySalaryResponseSerializer
    service_fn = staticmethod(svc.calculate_hourly_salary)

    @extend_schema(tags=["Calculators"], summary="Conversor de salario bruto/neto por hora, mes y año", request=ser.HourlySalaryRequestSerializer, responses={200: ser.HourlySalaryResponseSerializer})
    def post(self, request):
        return super().post(request)


EXTENDED_CALCULATOR_REGISTRY = {
    SavedCalculation.CalculatorType.RULE_OF_72: (ser.RuleOf72RequestSerializer, svc.calculate_rule_of_72, ser.RuleOf72ResponseSerializer),
    SavedCalculation.CalculatorType.CD_FIXED_DEPOSIT: (ser.CDFixedDepositRequestSerializer, svc.calculate_cd_fixed_deposit, ser.CDFixedDepositResponseSerializer),
    SavedCalculation.CalculatorType.PORTFOLIO_REBALANCE: (ser.PortfolioRebalanceRequestSerializer, svc.calculate_portfolio_rebalance, ser.PortfolioRebalanceResponseSerializer),
    SavedCalculation.CalculatorType.CREDIT_CARD_PAYOFF: (ser.CreditCardPayoffRequestSerializer, svc.calculate_credit_card_payoff, ser.CreditCardPayoffResponseSerializer),
    SavedCalculation.CalculatorType.AUTO_LOAN: (ser.AutoLoanRequestSerializer, svc.calculate_auto_loan, ser.AutoLoanResponseSerializer),
    SavedCalculation.CalculatorType.DEBT_PAYOFF: (ser.DebtPayoffRequestSerializer, svc.calculate_debt_payoff, ser.DebtPayoffResponseSerializer),
    SavedCalculation.CalculatorType.EAR_APR_CONVERTER: (ser.EARAPRConverterRequestSerializer, svc.calculate_ear_apr_converter, ser.EARAPRConverterResponseSerializer),
    SavedCalculation.CalculatorType.LOAN_COMPARISON: (ser.LoanComparisonRequestSerializer, svc.calculate_loan_comparison, ser.LoanComparisonResponseSerializer),
    SavedCalculation.CalculatorType.RENTAL_YIELD: (ser.RentalYieldRequestSerializer, svc.calculate_rental_yield, ser.RentalYieldResponseSerializer),
    SavedCalculation.CalculatorType.RENT_VS_BUY: (ser.RentVsBuyRequestSerializer, svc.calculate_rent_vs_buy, ser.RentVsBuyResponseSerializer),
    SavedCalculation.CalculatorType.MORTGAGE_REFINANCE: (ser.MortgageRefinanceRequestSerializer, svc.calculate_mortgage_refinance, ser.MortgageRefinanceResponseSerializer),
    SavedCalculation.CalculatorType.BUDGET_50_30_20: (ser.Budget503020RequestSerializer, svc.calculate_budget_50_30_20, ser.Budget503020ResponseSerializer),
    SavedCalculation.CalculatorType.NET_WORTH: (ser.NetWorthRequestSerializer, svc.calculate_net_worth, ser.NetWorthResponseSerializer),
    SavedCalculation.CalculatorType.FIRE_NUMBER: (ser.FIRENumberRequestSerializer, svc.calculate_fire_number, ser.FIRENumberResponseSerializer),
    SavedCalculation.CalculatorType.CRYPTO_PROFIT: (ser.CryptoProfitRequestSerializer, svc.calculate_crypto_profit, ser.CryptoProfitResponseSerializer),
    SavedCalculation.CalculatorType.STOCK_AVERAGE_PRICE: (ser.StockAveragePriceRequestSerializer, svc.calculate_stock_average_price, ser.StockAveragePriceResponseSerializer),
    SavedCalculation.CalculatorType.RISK_OF_RUIN: (ser.RiskOfRuinRequestSerializer, svc.calculate_risk_of_ruin, ser.RiskOfRuinResponseSerializer),
    SavedCalculation.CalculatorType.PROFIT_MARGIN: (ser.ProfitMarginRequestSerializer, svc.calculate_profit_margin, ser.ProfitMarginResponseSerializer),
    SavedCalculation.CalculatorType.VAT_TAX: (ser.VATTaxRequestSerializer, svc.calculate_vat_tax, ser.VATTaxResponseSerializer),
    SavedCalculation.CalculatorType.CAPITAL_GAINS_TAX: (ser.CapitalGainsTaxRequestSerializer, svc.calculate_capital_gains_tax, ser.CapitalGainsTaxResponseSerializer),
    SavedCalculation.CalculatorType.HOURLY_SALARY: (ser.HourlySalaryRequestSerializer, svc.calculate_hourly_salary, ser.HourlySalaryResponseSerializer),
}
