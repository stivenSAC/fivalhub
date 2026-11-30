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
