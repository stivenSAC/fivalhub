import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/features/auth/auth-provider";
import { CalculatorsWorkspace } from "@/features/finance/calculators-workspace";
import { ComparatorWorkspace } from "@/features/instruments/comparator-workspace";
import { getDictionary } from "@/i18n/config";

vi.mock("@/components/charts/echarts-box", () => ({
  EChartsBox: () => <div data-testid="echarts-mock" />,
}));

describe("Phase 4 Calculators and Comparator UI", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("CalculatorsWorkspace submits compound interest and displays deterministic KPIs", async () => {
    const fetchMock = vi
      .fn()
      // Initial AuthProvider /users/me/ -> 401
      .mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({}) })
      // POST /calculators/compound-interest/ -> 200
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          final_balance: "1210.00",
          total_contributed: "1000.00",
          total_interest: "210.00",
          schedule: [
            { year: 1, balance: "1100.00", contributed: "1000.00", interest_earned: "100.00" },
            { year: 2, balance: "1210.00", contributed: "1000.00", interest_earned: "210.00" },
          ],
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <CalculatorsWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    fireEvent.click(screen.getByRole("button", { name: dict.calculators.calculate }));
    expect(await screen.findByTestId("echarts-mock")).toBeInTheDocument();
    expect(screen.getByText(/1210,00|1\.210,00/)).toBeInTheDocument();
    expect(screen.getByText(dict.calculators.loginToSave)).toBeInTheDocument();
  });

  it("CalculatorsWorkspace renders all 14 tabs and lets authenticated users save and delete simulations", async () => {
    const fetchMock = vi
      .fn()
      // Initial AuthProvider /users/me/ -> 200 authenticated
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          id: "u1",
          email: "ana@example.com",
          first_name: "Ana",
          last_name: "Perez",
          is_verified: true,
          profile: { bio: "", country: "US", phone_number: "" },
          preference: {
            preferred_language: "es",
            base_currency: "USD",
            theme_mode: "light",
            display_density: "essential",
          },
        }),
      })
      // Initial GET /calculators/saved/ -> []
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => [],
      })
      // POST /calculators/real-return/ -> 200
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          after_tax_nominal_return_percent: "8.5000",
          real_return_percent: "5.3398",
          nominal_final_value: "25937.42",
          after_tax_final_value: "22609.83",
          real_final_value: "16823.75",
        }),
      })
      // POST /calculators/saved/ -> 201
      .mockResolvedValueOnce({
        ok: true,
        status: 201,
        json: async () => ({
          id: "calc-1",
          calculator_type: "real-return",
          title: "Mi simulación Fisher",
          input_parameters: { nominal_return_percent: "10" },
          result: { real_return_percent: "5.3398" },
          created_at: "2026-12-02T12:00:00Z",
        }),
      })
      // DELETE /calculators/saved/calc-1/ -> 204
      .mockResolvedValueOnce({
        ok: true,
        status: 204,
        json: async () => undefined,
      });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <CalculatorsWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(screen.getAllByRole("tab")).toHaveLength(14);
    expect(await screen.findByText(dict.calculators.savedEmpty)).toBeInTheDocument();

    // Switch to Real Return tab and calculate
    fireEvent.click(screen.getByRole("tab", { name: dict.calculators.tabs.realReturn }));
    fireEvent.click(screen.getByRole("button", { name: dict.calculators.calculate }));
    expect(await screen.findByText(/5,34%/)).toBeInTheDocument();

    // Save calculation
    const titleInput = screen.getByPlaceholderText(dict.calculators.savePlaceholder);
    fireEvent.change(titleInput, { target: { value: "Mi simulación Fisher" } });
    fireEvent.click(screen.getByRole("button", { name: dict.calculators.saveButton }));

    expect(await screen.findByText("Mi simulación Fisher")).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent(dict.calculators.savedSuccess);

    // Delete saved calculation
    fireEvent.click(screen.getByRole("button", { name: dict.calculators.deleteSaved }));
    expect(await screen.findByText(dict.calculators.savedEmpty)).toBeInTheDocument();
  });

  it("ComparatorWorkspace enforces min 2 assets and shows mixed currency warning", async () => {
    const fetchMock = vi
      .fn()
      // Initial AuthProvider /users/me/ -> 401
      .mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({}) })
      // POST /comparisons/instruments/ -> 200
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          range: "1M",
          currencies: ["EUR", "USD"],
          mixed_currencies: true,
          instruments: [
            {
              id: "1",
              name: "Apple Inc.",
              slug: "apple-inc",
              instrument_type: "STOCK",
              currency: "USD",
              country_code: "US",
              ticker: "AAPL",
              latest_quote: null,
              period_return_percent: "20.0000",
              normalized_series: [
                { timestamp: "2026-11-01T00:00:00Z", close: "100", normalized_value: "100.00" },
              ],
            },
            {
              id: "2",
              name: "SAP SE",
              slug: "sap-se",
              instrument_type: "STOCK",
              currency: "EUR",
              country_code: "DE",
              ticker: "SAP",
              latest_quote: null,
              period_return_percent: "5.0000",
              normalized_series: [
                { timestamp: "2026-11-01T00:00:00Z", close: "200", normalized_value: "100.00" },
              ],
            },
          ],
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <ComparatorWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    // Try with 0 instruments -> validation alert
    fireEvent.click(screen.getByRole("button", { name: dict.compare.run }));
    expect(await screen.findByRole("alert")).toHaveTextContent(dict.compare.minTwo);

    // Add 2 instruments
    const input = screen.getByPlaceholderText(dict.compare.inputPlaceholder);
    fireEvent.change(input, { target: { value: "apple-inc" } });
    fireEvent.click(screen.getByRole("button", { name: dict.compare.add }));
    fireEvent.change(input, { target: { value: "sap-se" } });
    fireEvent.click(screen.getByRole("button", { name: dict.compare.add }));

    fireEvent.click(screen.getByRole("button", { name: dict.compare.run }));
    expect(await screen.findByText(/EUR \/ USD/)).toBeInTheDocument();
    expect(screen.getByText("AAPL")).toBeInTheDocument();
    expect(screen.getByText("SAP")).toBeInTheDocument();
  });
});
