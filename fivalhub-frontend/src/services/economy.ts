import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type EconomyCountry = components["schemas"]["EconomyCountry"];
export type EconomicIndicator = components["schemas"]["EconomicIndicator"];
export type EconomicObservation = components["schemas"]["EconomicObservation"];
export type EconomicIndicatorHistory = components["schemas"]["EconomicIndicatorHistory"];
export type EconomicFrequency = components["schemas"]["EconomicFrequencyEnum"];

export function listEconomyCountries(): Promise<EconomyCountry[]> {
  return apiFetch<EconomyCountry[]>("/economy/countries/", { method: "GET" });
}

export function listEconomicIndicators(params?: {
  country_code?: string;
  frequency?: EconomicFrequency;
  q?: string;
}): Promise<EconomicIndicator[]> {
  const sp = new URLSearchParams();
  if (params?.country_code) sp.set("country_code", params.country_code);
  if (params?.frequency) sp.set("frequency", params.frequency);
  if (params?.q) sp.set("q", params.q);
  const qs = sp.toString() ? `?${sp.toString()}` : "";
  return apiFetch<EconomicIndicator[]>(`/economy/indicators/${qs}`, { method: "GET" });
}

export function getEconomicIndicatorHistory(
  id: string,
  params?: { start_date?: string; end_date?: string },
): Promise<EconomicIndicatorHistory> {
  const sp = new URLSearchParams();
  if (params?.start_date) sp.set("start_date", params.start_date);
  if (params?.end_date) sp.set("end_date", params.end_date);
  const qs = sp.toString() ? `?${sp.toString()}` : "";
  return apiFetch<EconomicIndicatorHistory>(
    `/economy/indicators/${encodeURIComponent(id)}/history/${qs}`,
    { method: "GET" },
  );
}
