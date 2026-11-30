import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type InstrumentComparisonRequest = components["schemas"]["InstrumentComparisonRequest"];
export type InstrumentComparisonResponse = components["schemas"]["InstrumentComparisonResponse"];

export function compareInstruments(
  payload: InstrumentComparisonRequest,
): Promise<InstrumentComparisonResponse> {
  return apiFetch<InstrumentComparisonResponse>("/comparisons/instruments/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
