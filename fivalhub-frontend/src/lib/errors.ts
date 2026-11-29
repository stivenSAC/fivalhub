import { ApiError } from "@/lib/api-client";

export function extractApiErrorMessage(err: unknown, fallback: string): string {
  if (!(err instanceof ApiError)) {
    return fallback;
  }

  const payload = err.payload;
  if (payload && typeof payload === "object") {
    if ("error" in payload) {
      const inner = (payload as { error?: { message?: unknown } }).error;
      if (inner && typeof inner.message === "string" && inner.message.trim()) {
        return inner.message;
      }
    }
    if ("detail" in payload && typeof (payload as { detail?: unknown }).detail === "string") {
      return (payload as { detail: string }).detail;
    }
    const firstFieldError = Object.values(payload as Record<string, unknown>).find(
      (val) => Array.isArray(val) && typeof val[0] === "string",
    );
    if (Array.isArray(firstFieldError) && typeof firstFieldError[0] === "string") {
      return firstFieldError[0];
    }
  }

  return fallback;
}
