import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/features/auth/auth-provider";
import { PersonalFinanceWorkspace } from "@/features/finance/personal-finance-workspace";
import { getDictionary } from "@/i18n/config";

vi.mock("@/components/charts/echarts-box", () => ({
  EChartsBox: () => <div data-testid="echarts-mock" />,
}));

describe("Phase 5B Personal Finance UI", () => {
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
        <PersonalFinanceWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(await screen.findByText(dict.finance.loginRequiredTitle)).toBeInTheDocument();
  });

  it("renders summary KPIs, ECharts, and allows creating a financial account", async () => {
    const accounts: Record<string, unknown>[] = [];
    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      const method = init?.method ?? "GET";

      if (url.includes("/users/me/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            id: "u1",
            email: "luis@example.com",
            first_name: "Luis",
            last_name: "Finance",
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
      if (url.includes("/finance/summary/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            base_currency: "USD",
            total_assets: "2200.00",
            total_liabilities: "0.00",
            net_worth: "2200.00",
            period_income: "1000.00",
            period_expense: "300.00",
            net_cash_flow: "700.00",
            savings_rate_percent: "70.0000",
            accounts_count: accounts.length,
            active_goals_count: 1,
            expense_by_category: [
              {
                category_id: "c1",
                name_es: "Comida",
                name_en: "Food",
                color: "#0F766E",
                amount: "300.00",
                share_percent: "100.0000",
              },
            ],
          }),
        };
      }
      if (url.includes("/finance/accounts/") && method === "POST") {
        const created = {
          id: "acc-1",
          name: "Banco Principal",
          account_type: "BANK",
          currency: "USD",
          initial_balance: "1500.00",
          current_balance: "1500.00",
          is_active: true,
          created_at: "2026-12-02T12:00:00Z",
          updated_at: "2026-12-02T12:00:00Z",
        };
        accounts.push(created);
        return { ok: true, status: 201, json: async () => created };
      }
      if (url.includes("/finance/accounts/")) {
        return { ok: true, status: 200, json: async () => accounts };
      }
      return { ok: true, status: 200, json: async () => [] };
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <PersonalFinanceWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(await screen.findByText(dict.finance.kpiNetWorth)).toBeInTheDocument();
    expect(screen.getAllByTestId("echarts-mock")).toHaveLength(2);

    fireEvent.change(screen.getByLabelText(dict.finance.accountName), {
      target: { value: "Banco Principal" },
    });
    fireEvent.click(screen.getByRole("button", { name: dict.finance.addAccount }));

    expect(await screen.findByText("Banco Principal")).toBeInTheDocument();
  });
});
