import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/features/auth/auth-provider";
import { CalculatorRunner } from "@/features/calculators/calculator-runner";
import { CalculatorsHub } from "@/features/calculators/calculators-hub";
import {
  ALL_CALCULATORS,
  CALCULATORS_BY_SLUG,
  getCalculatorBySlug,
} from "@/features/calculators/catalog";
import { getDictionary } from "@/i18n/config";

vi.mock("@/components/charts/echarts-box", () => ({
  EChartsBox: () => <div data-testid="echarts-mock" />,
}));

describe("35-Calculator SEO/GEO Catalog, Hub, and Runner", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("exposes 35 unique bilingual calculators with valid SEO/GEO metadata and internal links", () => {
    expect(ALL_CALCULATORS).toHaveLength(35);
    const slugs = new Set(ALL_CALCULATORS.map((c) => c.slug));
    expect(slugs.size).toBe(35);

    for (const calc of ALL_CALCULATORS) {
      expect(calc.title.es.length).toBeGreaterThan(5);
      expect(calc.title.en.length).toBeGreaterThan(5);
      expect(calc.seoTitle.es.length).toBeGreaterThan(10);
      expect(calc.seoTitle.en.length).toBeGreaterThan(10);
      expect(calc.seoDescription.es.length).toBeGreaterThan(30);
      expect(calc.seoDescription.en.length).toBeGreaterThan(30);
      expect(calc.faqs.length).toBeGreaterThanOrEqual(3);
      expect(calc.fields.length).toBeGreaterThanOrEqual(1);
      expect(calc.kpis.length).toBeGreaterThanOrEqual(1);
      for (const rel of calc.relatedSlugs) {
        expect(CALCULATORS_BY_SLUG[rel]).toBeDefined();
      }
    }
  });

  it("CalculatorsHub renders all 35 calculators, filters by category and search query, and links to dedicated pages", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({ ok: false, status: 401, json: async () => ({}) }),
    );

    render(
      <AuthProvider>
        <CalculatorsHub locale="es" dict={dict} />
      </AuthProvider>,
    );

    const calcLinks = screen
      .getAllByRole("link")
      .filter((a) => a.getAttribute("href")?.startsWith("/es/calculators/"));
    expect(calcLinks).toHaveLength(35);

    // Filter by Real Estate category (4 calculators)
    fireEvent.click(screen.getByRole("tab", { name: /Bienes Raíces e Hipotecas/ }));
    const realEstateLinks = screen
      .getAllByRole("link")
      .filter((a) => a.getAttribute("href")?.startsWith("/es/calculators/"));
    expect(realEstateLinks).toHaveLength(4);

    // Reset to All and search for CDT
    fireEvent.click(screen.getByRole("tab", { name: /Todas/ }));
    const searchInput = screen.getByPlaceholderText(dict.calculators.hubSearchPlaceholder);
    fireEvent.change(searchInput, { target: { value: "CDT" } });

    const cdtLink = await screen.findByRole("link", {
      name: /Simulador de CDT/,
    });
    expect(cdtLink).toHaveAttribute("href", "/es/calculators/cd-fixed-deposit");
  });

  it("CalculatorRunner submits extended calculator (cd-fixed-deposit) with numeric select coercion and renders KPIs", async () => {
    const cdtCalc = getCalculatorBySlug("cd-fixed-deposit")!;
    const fetchMock = vi
      .fn()
      // Initial AuthProvider /users/me/ -> 401
      .mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({}) })
      // POST /calculators/cd-fixed-deposit/ -> 200
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          gross_interest: "511898.61",
          tax_withheld: "20475.94",
          net_interest: "491422.67",
          final_net_amount: "10491422.67",
          net_effective_annual_rate_percent: "10.0684",
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <CalculatorRunner calc={cdtCalc} locale="es" dict={dict} />
      </AuthProvider>,
    );

    fireEvent.click(screen.getByRole("button", { name: dict.calculators.calculate }));

    expect(await screen.findByText(/10,07%/)).toBeInTheDocument();
    expect(screen.getByText(/10\.491\.422,67|10491422,67/)).toBeInTheDocument();

    // Verify day_count_basis was sent as integer 365
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));
    const postCall = fetchMock.mock.calls[1]!;
    expect(String(postCall[0])).toContain("/calculators/cd-fixed-deposit/");
    const body = JSON.parse(String((postCall[1] as RequestInit).body));
    expect(body.day_count_basis).toBe(365);
    expect(body.term_days).toBe(180);
  });

  it("CalculatorRunner supports dynamic list rows and semantic schedule table (portfolio-rebalance)", async () => {
    const rebalanceCalc = getCalculatorBySlug("portfolio-rebalance")!;
    const fetchMock = vi
      .fn()
      // Initial AuthProvider /users/me/ -> 401
      .mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({}) })
      // POST /calculators/portfolio-rebalance/ -> 200
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          current_total_value: "10000.00",
          new_total_value: "11000.00",
          total_to_buy: "1400.00",
          total_to_sell: "400.00",
          actions: [
            {
              name: "SPY (S&P 500)",
              current_value: "7000.00",
              current_percent: "70.0000",
              target_percent: "60.0000",
              target_value: "6600.00",
              trade_amount: "-400.00",
              action: "SELL",
            },
            {
              name: "BND (Bonos)",
              current_value: "2000.00",
              current_percent: "20.0000",
              target_percent: "30.0000",
              target_value: "3300.00",
              trade_amount: "1300.00",
              action: "BUY",
            },
          ],
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <CalculatorRunner calc={rebalanceCalc} locale="es" dict={dict} />
      </AuthProvider>,
    );

    // Add a new holding row
    fireEvent.click(screen.getByRole("button", { name: dict.calculators.addRow }));
    fireEvent.click(screen.getByRole("button", { name: dict.calculators.calculate }));

    expect(await screen.findByText("Vender")).toBeInTheDocument();
    expect(screen.getByText("Comprar")).toBeInTheDocument();
    expect(screen.getByRole("table")).toBeInTheDocument();
  });
});
