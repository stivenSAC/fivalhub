import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type Portfolio = components["schemas"]["Portfolio"];
export type PortfolioCreate = components["schemas"]["PortfolioCreate"];
export type PortfolioType = components["schemas"]["PortfolioTypeEnum"];
export type PortfolioTransaction = components["schemas"]["PortfolioTransaction"];
export type PortfolioTransactionCreate = components["schemas"]["PortfolioTransactionCreate"];
export type TransactionType = components["schemas"]["PortfolioTransactionTypeEnum"];
export type PortfolioPosition = components["schemas"]["PortfolioPosition"];
export type PortfolioPerformance = components["schemas"]["PortfolioPerformance"];
export type PortfolioAllocation = components["schemas"]["PortfolioAllocation"];

export function listPortfolios(portfolioType?: PortfolioType): Promise<Portfolio[]> {
  const qs = portfolioType ? `?portfolio_type=${encodeURIComponent(portfolioType)}` : "";
  return apiFetch<Portfolio[]>(`/portfolios/${qs}`, { method: "GET" });
}

export function createPortfolio(payload: PortfolioCreate): Promise<Portfolio> {
  return apiFetch<Portfolio>("/portfolios/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function deletePortfolio(id: string): Promise<void> {
  return apiFetch<void>(`/portfolios/${encodeURIComponent(id)}/`, {
    method: "DELETE",
  });
}

export function listPortfolioTransactions(id: string): Promise<PortfolioTransaction[]> {
  return apiFetch<PortfolioTransaction[]>(
    `/portfolios/${encodeURIComponent(id)}/transactions/`,
    { method: "GET" },
  );
}

export function registerPortfolioTransaction(
  id: string,
  payload: PortfolioTransactionCreate,
): Promise<PortfolioTransaction> {
  return apiFetch<PortfolioTransaction>(
    `/portfolios/${encodeURIComponent(id)}/transactions/`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export function getPortfolioPositions(id: string): Promise<PortfolioPosition[]> {
  return apiFetch<PortfolioPosition[]>(
    `/portfolios/${encodeURIComponent(id)}/positions/`,
    { method: "GET" },
  );
}

export function getPortfolioPerformance(id: string): Promise<PortfolioPerformance> {
  return apiFetch<PortfolioPerformance>(
    `/portfolios/${encodeURIComponent(id)}/performance/`,
    { method: "GET" },
  );
}

export function getPortfolioAllocation(id: string): Promise<PortfolioAllocation> {
  return apiFetch<PortfolioAllocation>(
    `/portfolios/${encodeURIComponent(id)}/allocation/`,
    { method: "GET" },
  );
}
