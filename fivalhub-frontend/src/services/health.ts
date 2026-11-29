import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type HealthStatus = components["schemas"]["HealthCheck"];

export async function getBackendHealth(): Promise<HealthStatus | null> {
  try {
    return await apiFetch<HealthStatus>("/health/", { cache: "no-store" });
  } catch {
    return null;
  }
}
