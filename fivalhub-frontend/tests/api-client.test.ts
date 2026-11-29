import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, apiFetch } from "@/lib/api-client";
import { extractApiErrorMessage } from "@/lib/errors";

describe("apiFetch", () => {
  beforeEach(() => {
    document.cookie = "csrftoken=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("includes credentials and attaches X-CSRFToken only on mutating requests", async () => {
    document.cookie = "csrftoken=csrf-secret-123; path=/";
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ status: "ok" }),
    });
    vi.stubGlobal("fetch", fetchMock);

    await apiFetch("/health/", { method: "GET" });
    const getCall = fetchMock.mock.calls[0]?.[1] as RequestInit;
    expect(getCall.credentials).toBe("include");
    expect((getCall.headers as Headers).get("X-CSRFToken")).toBeNull();

    await apiFetch("/auth/logout/", { method: "POST" });
    const postCall = fetchMock.mock.calls[1]?.[1] as RequestInit;
    expect(postCall.credentials).toBe("include");
    expect((postCall.headers as Headers).get("X-CSRFToken")).toBe("csrf-secret-123");
  });

  it("returns undefined for 204 No Content responses", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 204,
      }),
    );

    const result = await apiFetch<void>("/some-resource/", { method: "DELETE" });
    expect(result).toBeUndefined();
  });

  it("throws ApiError with parsed JSON payload on error responses", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 403,
        json: async () => ({
          error: { code: "EMAIL_NOT_VERIFIED", message: "Email is not verified." },
        }),
      }),
    );

    await expect(apiFetch("/auth/login/", { method: "POST" })).rejects.toMatchObject({
      name: "ApiError",
      status: 403,
      payload: {
        error: { code: "EMAIL_NOT_VERIFIED", message: "Email is not verified." },
      },
    });
  });

  it("handles non-JSON error bodies gracefully", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 502,
        json: async () => {
          throw new SyntaxError("Unexpected token <");
        },
      }),
    );

    await expect(apiFetch("/health/")).rejects.toMatchObject({
      name: "ApiError",
      status: 502,
      payload: undefined,
    });
  });
});

describe("extractApiErrorMessage", () => {
  it("extracts nested error.message, detail, field errors, and falls back safely", () => {
    expect(
      extractApiErrorMessage(
        new ApiError(401, "API error 401", {
          error: { code: "INVALID_CREDENTIALS", message: "Invalid email or password." },
        }),
        "Fallback",
      ),
    ).toBe("Invalid email or password.");

    expect(
      extractApiErrorMessage(
        new ApiError(403, "API error 403", { detail: "CSRF Failed" }),
        "Fallback",
      ),
    ).toBe("CSRF Failed");

    expect(
      extractApiErrorMessage(
        new ApiError(400, "API error 400", {
          email: ["A user with this email already exists."],
        }),
        "Fallback",
      ),
    ).toBe("A user with this email already exists.");

    expect(extractApiErrorMessage(new Error("Network down"), "Fallback")).toBe("Fallback");
  });
});
