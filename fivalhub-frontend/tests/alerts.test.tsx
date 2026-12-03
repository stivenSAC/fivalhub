import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AlertsWorkspace } from "@/features/alerts/alerts-workspace";
import { AuthProvider } from "@/features/auth/auth-provider";
import { getDictionary } from "@/i18n/config";

describe("Phase 5C Alerts, Favorites & Notifications UI", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("prompts login when unauthenticated", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({}) }),
    );

    render(
      <AuthProvider>
        <AlertsWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(await screen.findByText(dict.alerts.loginRequiredTitle)).toBeInTheDocument();
  });

  it("creates an alert and marks a notification as read", async () => {
    const alerts: Record<string, unknown>[] = [];
    const notifications = [
      {
        id: "n-1",
        notification_type: "ALERT_TRIGGERED",
        title: "Apple Inc.: PRICE_ABOVE",
        message: "Apple Inc. reached 195.00",
        metadata: {},
        read_at: null as string | null,
        is_read: false,
        created_at: "2026-12-02T12:00:00Z",
      },
    ];

    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      const method = init?.method ?? "GET";

      if (url.includes("/users/me/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            id: "u1",
            email: "sofia@example.com",
            first_name: "Sofia",
            last_name: "Alert",
            is_verified: true,
            profile: { bio: "", country: "US", phone_number: "" },
            preference: {
              preferred_language: "es",
              base_currency: "USD",
              theme_mode: "light",
              display_density: "essential",
            },
          }),
        };
      }
      if (url.endsWith("/alerts/") && method === "POST") {
        const created = {
          id: "al-1",
          instrument_id: "i1",
          instrument_slug: "apple-inc",
          instrument_name: "Apple Inc.",
          condition_type: "PRICE_ABOVE",
          threshold: "200.00000000",
          currency: "USD",
          is_active: true,
          frequency: "ONCE",
          last_triggered_at: null,
          created_at: "2026-12-02T12:00:00Z",
          updated_at: "2026-12-02T12:00:00Z",
        };
        alerts.push(created);
        return { ok: true, status: 201, json: async () => created };
      }
      if (url.includes("/alerts/")) {
        return { ok: true, status: 200, json: async () => alerts };
      }
      if (url.includes("/notifications/n-1/") && method === "PATCH") {
        const first = notifications[0];
        if (first) {
          first.is_read = true;
          first.read_at = "2026-12-02T12:05:00Z";
        }
        return { ok: true, status: 200, json: async () => first };
      }
      if (url.includes("/notifications/")) {
        return { ok: true, status: 200, json: async () => notifications };
      }
      return { ok: true, status: 200, json: async () => [] };
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <AlertsWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(await screen.findByText("Apple Inc.: PRICE_ABOVE")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText(dict.alerts.instrumentSlug), {
      target: { value: "apple-inc" },
    });
    fireEvent.click(screen.getByRole("button", { name: dict.alerts.createButton }));
    expect(await screen.findByText("Apple Inc.")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: dict.alerts.markRead }));
    expect(await screen.findByText(dict.alerts.readBadge)).toBeInTheDocument();
  });
});
