import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type Broker = components["schemas"]["Broker"];
export type BrokerComparisonRequest = components["schemas"]["BrokerComparisonRequest"];
export type BrokerComparisonResponse = components["schemas"]["BrokerComparisonResponse"];

export function listBrokers(params?: {
  country?: string;
  regulator?: string;
  asset_type?: string;
  q?: string;
}): Promise<Broker[]> {
  const sp = new URLSearchParams();
  if (params?.country) sp.set("country", params.country);
  if (params?.regulator) sp.set("regulator", params.regulator);
  if (params?.asset_type) sp.set("asset_type", params.asset_type);
  if (params?.q) sp.set("q", params.q);
  const qs = sp.toString() ? `?${sp.toString()}` : "";
  return apiFetch<Broker[]>(`/brokers/${qs}`, { method: "GET" });
}

export function compareBrokers(
  payload: BrokerComparisonRequest,
): Promise<BrokerComparisonResponse> {
  return apiFetch<BrokerComparisonResponse>("/comparisons/brokers/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
