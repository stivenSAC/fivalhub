import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type FinancialAccount = components["schemas"]["FinancialAccount"];
export type FinancialAccountCreate = components["schemas"]["FinancialAccountCreate"];
export type AccountType = components["schemas"]["AccountTypeEnum"];
export type FinanceCategory = components["schemas"]["FinanceCategory"];
export type FinanceCategoryCreate = components["schemas"]["FinanceCategoryCreate"];
export type CategoryType = components["schemas"]["CategoryTypeEnum"];
export type PersonalTransaction = components["schemas"]["PersonalTransaction"];
export type PersonalTransactionCreate = components["schemas"]["PersonalTransactionCreate"];
export type PersonalTransactionType = components["schemas"]["PersonalTransactionTypeEnum"];
export type Budget = components["schemas"]["Budget"];
export type BudgetCreate = components["schemas"]["BudgetCreate"];
export type BudgetPeriod = components["schemas"]["PeriodEnum"];
export type SavingsGoal = components["schemas"]["SavingsGoal"];
export type SavingsGoalCreate = components["schemas"]["SavingsGoalCreate"];
export type SavingsGoalUpdate = components["schemas"]["PatchedSavingsGoalUpdate"];
export type FinanceSummary = components["schemas"]["FinanceSummary"];

export function getFinanceSummary(): Promise<FinanceSummary> {
  return apiFetch<FinanceSummary>("/finance/summary/", { method: "GET" });
}

export function listFinanceAccounts(): Promise<FinancialAccount[]> {
  return apiFetch<FinancialAccount[]>("/finance/accounts/", { method: "GET" });
}

export function createFinanceAccount(payload: FinancialAccountCreate): Promise<FinancialAccount> {
  return apiFetch<FinancialAccount>("/finance/accounts/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function deleteFinanceAccount(id: string): Promise<void> {
  return apiFetch<void>(`/finance/accounts/${encodeURIComponent(id)}/`, {
    method: "DELETE",
  });
}

export function listFinanceCategories(): Promise<FinanceCategory[]> {
  return apiFetch<FinanceCategory[]>("/finance/categories/", { method: "GET" });
}

export function createFinanceCategory(payload: FinanceCategoryCreate): Promise<FinanceCategory> {
  return apiFetch<FinanceCategory>("/finance/categories/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listFinanceTransactions(): Promise<PersonalTransaction[]> {
  return apiFetch<PersonalTransaction[]>("/finance/transactions/", { method: "GET" });
}

export function createFinanceTransaction(
  payload: PersonalTransactionCreate,
): Promise<PersonalTransaction> {
  return apiFetch<PersonalTransaction>("/finance/transactions/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function deleteFinanceTransaction(id: string): Promise<void> {
  return apiFetch<void>(`/finance/transactions/${encodeURIComponent(id)}/`, {
    method: "DELETE",
  });
}

export function listBudgets(): Promise<Budget[]> {
  return apiFetch<Budget[]>("/finance/budgets/", { method: "GET" });
}

export function createBudget(payload: BudgetCreate): Promise<Budget> {
  return apiFetch<Budget>("/finance/budgets/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function deleteBudget(id: string): Promise<void> {
  return apiFetch<void>(`/finance/budgets/${encodeURIComponent(id)}/`, {
    method: "DELETE",
  });
}

export function listSavingsGoals(): Promise<SavingsGoal[]> {
  return apiFetch<SavingsGoal[]>("/finance/goals/", { method: "GET" });
}

export function createSavingsGoal(payload: SavingsGoalCreate): Promise<SavingsGoal> {
  return apiFetch<SavingsGoal>("/finance/goals/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateSavingsGoal(id: string, payload: SavingsGoalUpdate): Promise<SavingsGoal> {
  return apiFetch<SavingsGoal>(`/finance/goals/${encodeURIComponent(id)}/`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function deleteSavingsGoal(id: string): Promise<void> {
  return apiFetch<void>(`/finance/goals/${encodeURIComponent(id)}/`, {
    method: "DELETE",
  });
}
