import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/features/auth/auth-provider";
import { EconomyWorkspace } from "@/features/economy/economy-workspace";
import { getDictionary } from "@/i18n/config";

vi.mock("@/components/charts/echarts-box", () => ({
  EChartsBox: () => <div data-testid="echarts-mock" />,
}));

describe("Phase 6A Macro Economy UI", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("loads countries, indicators table with provenance, and historical ECharts series", async () => {
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/users/me/")) {
        return { ok: false, status: 401, json: async () => ({}) };
      }
      if (url.includes("/economy/countries/")) {
        return {
          ok: true,
          status: 200,
          json: async () => [
            { country_code: "US", indicators_count: 1, latest_period_date: "2026-02-01" },
          ],
        };
      }
      if (url.includes("/history/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            indicator: {
              id: "ind-1",
              name: "US CPI YoY",
              code: "CPIAUCSL",
              country_code: "US",
              unit: "%",
              frequency: "MONTHLY",
              description: "Consumer Price Index",
              source_name: "FRED",
              source_code: "fred",
              attribution_text: "Federal Reserve Bank of St. Louis (FRED)",
              latest_value: "2.850000",
              latest_period_date: "2026-02-01",
              latest_publication_date: "2026-03-12",
            },
            observations: [
              {
                id: "o1",
                period_date: "2026-01-01",
                value: "3.000000",
                publication_date: "2026-02-12",
                revision_date: null,
                source_name: "FRED",
                source_code: "fred",
              },
              {
                id: "o2",
                period_date: "2026-02-01",
                value: "2.850000",
                publication_date: "2026-03-12",
                revision_date: null,
                source_name: "FRED",
                source_code: "fred",
              },
            ],
          }),
        };
      }
      if (url.includes("/economy/indicators/")) {
        return {
          ok: true,
          status: 200,
          json: async () => [
            {
              id: "ind-1",
              name: "US CPI YoY",
              code: "CPIAUCSL",
              country_code: "US",
              unit: "%",
              frequency: "MONTHLY",
              description: "Consumer Price Index",
              source_name: "FRED",
              source_code: "fred",
              attribution_text: "Federal Reserve Bank of St. Louis (FRED)",
              latest_value: "2.850000",
              latest_period_date: "2026-02-01",
              latest_publication_date: "2026-03-12",
            },
          ],
        };
      }
      return { ok: true, status: 200, json: async () => [] };
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <EconomyWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(await screen.findByText("US CPI YoY")).toBeInTheDocument();
    expect(await screen.findByTestId("echarts-mock")).toBeInTheDocument();
    expect(screen.getByText("Federal Reserve Bank of St. Louis (FRED)")).toBeInTheDocument();
  });
});
