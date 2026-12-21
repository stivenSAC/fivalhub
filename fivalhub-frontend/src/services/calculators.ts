import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type CompoundInterestRequest = components["schemas"]["CompoundInterestRequest"];
export type CompoundInterestResponse = components["schemas"]["CompoundInterestResponse"];
export type LoanRequest = components["schemas"]["LoanRequest"];
export type LoanResponse = components["schemas"]["LoanResponse"];
export type InvestmentReturnRequest = components["schemas"]["InvestmentReturnRequest"];
export type InvestmentReturnResponse = components["schemas"]["InvestmentReturnResponse"];
export type InflationRequest = components["schemas"]["InflationRequest"];
export type InflationResponse = components["schemas"]["InflationResponse"];
export type DividendRequest = components["schemas"]["DividendRequest"];
export type DividendResponse = components["schemas"]["DividendResponse"];
export type DCARequest = components["schemas"]["DCARequest"];
export type DCAResponse = components["schemas"]["DCAResponse"];
export type MortgageRequest = components["schemas"]["MortgageRequest"];
export type MortgageResponse = components["schemas"]["MortgageResponse"];
export type RetirementRequest = components["schemas"]["RetirementRequest"];
export type RetirementResponse = components["schemas"]["RetirementResponse"];
export type SavingsGoalRequest = components["schemas"]["SavingsGoalRequest"];
export type SavingsGoalResponse = components["schemas"]["SavingsGoalResponse"];
export type EmergencyFundRequest = components["schemas"]["EmergencyFundRequest"];
export type EmergencyFundResponse = components["schemas"]["EmergencyFundResponse"];
export type CurrencyConversionRequest = components["schemas"]["CurrencyConversionRequest"];
export type CurrencyConversionResponse = components["schemas"]["CurrencyConversionResponse"];
export type BreakEvenRequest = components["schemas"]["BreakEvenRequest"];
export type BreakEvenResponse = components["schemas"]["BreakEvenResponse"];
export type PositionSizeRequest = components["schemas"]["PositionSizeRequest"];
export type PositionSizeResponse = components["schemas"]["PositionSizeResponse"];
export type RealReturnRequest = components["schemas"]["RealReturnRequest"];
export type RealReturnResponse = components["schemas"]["RealReturnResponse"];
export type CalculatorTypeEnum = components["schemas"]["CalculatorTypeEnum"];
export type SavedCalculationCreateRequest = components["schemas"]["SavedCalculationCreate"];
export type SavedCalculation = components["schemas"]["SavedCalculation"];

export function runCompoundInterest(
  payload: CompoundInterestRequest,
): Promise<CompoundInterestResponse> {
  return apiFetch<CompoundInterestResponse>("/calculators/compound-interest/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runLoanAmortization(payload: LoanRequest): Promise<LoanResponse> {
  return apiFetch<LoanResponse>("/calculators/loan/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runInvestmentReturn(
  payload: InvestmentReturnRequest,
): Promise<InvestmentReturnResponse> {
  return apiFetch<InvestmentReturnResponse>("/calculators/investment-return/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runInflation(payload: InflationRequest): Promise<InflationResponse> {
  return apiFetch<InflationResponse>("/calculators/inflation/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runDividendProjection(payload: DividendRequest): Promise<DividendResponse> {
  return apiFetch<DividendResponse>("/calculators/dividend/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runDCASimulation(payload: DCARequest): Promise<DCAResponse> {
  return apiFetch<DCAResponse>("/calculators/dca/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runMortgage(payload: MortgageRequest): Promise<MortgageResponse> {
  return apiFetch<MortgageResponse>("/calculators/mortgage/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runRetirement(payload: RetirementRequest): Promise<RetirementResponse> {
  return apiFetch<RetirementResponse>("/calculators/retirement/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runSavingsGoal(payload: SavingsGoalRequest): Promise<SavingsGoalResponse> {
  return apiFetch<SavingsGoalResponse>("/calculators/savings-goal/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runEmergencyFund(payload: EmergencyFundRequest): Promise<EmergencyFundResponse> {
  return apiFetch<EmergencyFundResponse>("/calculators/emergency-fund/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runCurrencyConversion(
  payload: CurrencyConversionRequest,
): Promise<CurrencyConversionResponse> {
  return apiFetch<CurrencyConversionResponse>("/calculators/currency-conversion/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runBreakEven(payload: BreakEvenRequest): Promise<BreakEvenResponse> {
  return apiFetch<BreakEvenResponse>("/calculators/break-even/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runPositionSize(payload: PositionSizeRequest): Promise<PositionSizeResponse> {
  return apiFetch<PositionSizeResponse>("/calculators/position-size/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function runRealReturn(payload: RealReturnRequest): Promise<RealReturnResponse> {
  return apiFetch<RealReturnResponse>("/calculators/real-return/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listSavedCalculations(
  calculatorType?: CalculatorTypeEnum,
): Promise<SavedCalculation[]> {
  const qs = calculatorType ? `?calculator_type=${encodeURIComponent(calculatorType)}` : "";
  return apiFetch<SavedCalculation[]>(`/calculators/saved/${qs}`, {
    method: "GET",
  });
}

export function saveCalculation(
  payload: SavedCalculationCreateRequest,
): Promise<SavedCalculation> {
  return apiFetch<SavedCalculation>("/calculators/saved/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function deleteSavedCalculation(id: string): Promise<void> {
  return apiFetch<void>(`/calculators/saved/${encodeURIComponent(id)}/`, {
    method: "DELETE",
  });
}

export function runCalculatorBySlug(
  slug: CalculatorTypeEnum,
  payload: Record<string, unknown>,
): Promise<Record<string, unknown>> {
  return apiFetch<Record<string, unknown>>(`/calculators/${encodeURIComponent(slug)}/`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
