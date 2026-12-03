import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/features/auth/auth-provider";
import { PortfoliosWorkspace } from "@/features/portfolios/portfolios-workspace";
import { getDictionary } from "@/i18n/config";

vi.mock("@/components/charts/echarts-box", () => ({
  EChartsBox: () => <div data-testid="echarts-mock" />,
}));

describe("Phase 5A Portfolios UI", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("prompts login when user is unauthenticated", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({}) });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <PortfoliosWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(await screen.findByText(dict.portfolios.loginRequiredTitle)).toBeInTheDocument();
  });

  it("creates a virtual portfolio and renders KPIs, positions, and ECharts visualizations", async () => {
    const portfolio = {
      id: "port-1",
      name: "Cartera Core",
      portfolio_type: "VIRTUAL",
      base_currency: "USD",
      initial_cash: "10000.00",
      description: "",
      benchmark_instrument_id: null,
      benchmark_instrument_slug: null,
      benchmark_instrument_name: null,
      is_active: true,
      created_at: "2026-12-02T12:00:00Z",
      updated_at: "2026-12-02T12:00:00Z",
    };

    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      const method = init?.method ?? "GET";

      if (url.includes("/users/me/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            id: "u1",
            email: "ana@example.com",
            first_name: "Ana",
            last_name: "Investor",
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
      if (url.includes("/portfolios/?portfolio_type=")) {
        return { ok: true, status: 200, json: async () => [] };
      }
      if (url.endsWith("/portfolios/") && method === "POST") {
        return { ok: true, status: 201, json: async () => portfolio };
      }
      if (url.includes("/positions/")) {
        return {
          ok: true,
          status: 200,
          json: async () => [
            {
              instrument_id: "i1",
              instrument_slug: "apple-inc",
              instrument_name: "Apple Inc.",
              instrument_type: "STOCK",
              ticker: "AAPL",
              instrument_currency: "USD",
              quantity: "10.00000000",
              average_cost: "150.00000000",
              invested_amount: "1500.00",
              realized_pnl: "0.00",
              current_price: "180.00000000",
              fx_rate_to_base: "1.00000000",
              market_price_base: "180.00000000",
              market_value: "1800.00",
              unrealized_pnl: "300.00",
              unrealized_pnl_percent: "20.0000",
              data_status: "EOD",
              price_timestamp: "2026-12-02T12:00:00Z",
            },
          ],
        };
      }
      if (url.includes("/performance/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            portfolio_id: "port-1",
            portfolio_type: "VIRTUAL",
            base_currency: "USD",
            cash_balance: "8500.00",
            invested_amount: "1500.00",
            holdings_market_value: "1800.00",
            total_value: "10300.00",
            unrealized_pnl: "300.00",
            realized_pnl: "0.00",
            total_pnl: "300.00",
            total_return_percent: "20.0000",
            benchmark_slug: null,
            benchmark_name: null,
            series: [
              {
                date: "2026-12-01",
                portfolio_value: "10000.00",
                portfolio_return_percent: "0.0000",
                benchmark_value: null,
                benchmark_return_percent: null,
              },
              {
                date: "2026-12-02",
                portfolio_value: "10300.00",
                portfolio_return_percent: "3.0000",
                benchmark_value: null,
                benchmark_return_percent: null,
              },
            ],
          }),
        };
      }
      if (url.includes("/allocation/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            portfolio_id: "port-1",
            base_currency: "USD",
            total_value: "10300.00",
            by_asset: [
              { label: "CASH", key: "cash", value: "8500.00", weight_percent: "82.5243" },
              { label: "AAPL", key: "apple-inc", value: "1800.00", weight_percent: "17.4757" },
            ],
            by_type: [
              { label: "CASH", key: "CASH", value: "8500.00", weight_percent: "82.5243" },
              { label: "STOCK", key: "STOCK", value: "1800.00", weight_percent: "17.4757" },
            ],
            by_currency: [
              { label: "USD", key: "USD", value: "10300.00", weight_percent: "100.0000" },
            ],
          }),
        };
      }
      if (url.includes("/transactions/")) {
        return { ok: true, status: 200, json: async () => [] };
      }
      return { ok: true, status: 200, json: async () => ({}) };
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <PortfoliosWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(await screen.findByRole("tab", { name: dict.portfolios.tabVirtual })).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: dict.portfolios.tabPersonal })).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText(dict.portfolios.nameLabel), {
      target: { value: "Cartera Core" },
    });
    fireEvent.click(screen.getByRole("button", { name: dict.portfolios.createButton }));

    expect(await screen.findByText("AAPL")).toBeInTheDocument();
    expect(screen.getAllByTestId("echarts-mock")).toHaveLength(2);
  });
});
