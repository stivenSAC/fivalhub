import { apiFetch } from "@/lib/api-client";

export interface HealthStatus {
  status: string;
  database: string;
  version: string;
}

export async function getBackendHealth(): Promise<HealthStatus | null> {
  try {
    return await apiFetch<HealthStatus>("/health/", { cache: "no-store" });
  } catch {
    return null;
  }
}
