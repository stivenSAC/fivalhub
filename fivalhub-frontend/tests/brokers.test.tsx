import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { BrokersWorkspace } from "@/features/brokers/brokers-workspace";
import { getDictionary } from "@/i18n/config";

describe("Phase 6D Brokers Directory & Comparator UI", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("enforces min 2 brokers and displays side-by-side comparison table", async () => {
    const sampleBrokers = [
      {
        id: "b1",
        name: "Interactive Brokers",
        slug: "interactive-brokers",
        website: "https://www.interactivebrokers.com",
        logo_url: "",
        description_es: "",
        description_en: "",
        headquarters_country: "US",
        supported_countries: ["US", "CO"],
        regulators: ["SEC", "FCA"],
        supported_assets: ["STOCK", "ETF"],
        base_currencies: ["USD"],
        min_deposit: "0.00",
        min_deposit_currency: "USD",
        stock_commission_text: "$0.005/share",
        fx_fee_percent: "0.0020",
        inactivity_fee_text: "None",
        has_fractional_shares: true,
        has_demo_account: true,
        affiliate_url: "",
      },
      {
        id: "b2",
        name: "XTB",
        slug: "xtb",
        website: "https://www.xtb.com",
        logo_url: "",
        description_es: "",
        description_en: "",
        headquarters_country: "PL",
        supported_countries: ["CO", "ES"],
        regulators: ["KNF", "FCA"],
        supported_assets: ["STOCK", "ETF"],
        base_currencies: ["USD", "EUR"],
        min_deposit: "10.00",
        min_deposit_currency: "USD",
        stock_commission_text: "0%",
        fx_fee_percent: "0.5000",
        inactivity_fee_text: "None",
        has_fractional_shares: true,
        has_demo_account: true,
        affiliate_url: "",
      },
    ];

    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.includes("/comparisons/brokers/") && init?.method === "POST") {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            country_code: null,
            lowest_min_deposit_slug: "interactive-brokers",
            lowest_fx_fee_slug: "interactive-brokers",
            common_regulators: ["FCA"],
            brokers: sampleBrokers.map((b) => ({ ...b, available_in_country: null })),
          }),
        };
      }
      return { ok: true, status: 200, json: async () => sampleBrokers };
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<BrokersWorkspace locale="es" dict={dict} />);

    expect(await screen.findByText("Interactive Brokers")).toBeInTheDocument();
    expect(screen.getByText("XTB")).toBeInTheDocument();

    // Clicking compare with 0 selected shows minTwo alert
    fireEvent.click(screen.getByRole("button", { name: new RegExp(dict.brokers.compareButton) }));
    expect(await screen.findByRole("alert")).toHaveTextContent(dict.brokers.minTwo);

    // Select both and compare
    fireEvent.click(screen.getByLabelText("Interactive Brokers"));
    fireEvent.click(screen.getByLabelText("XTB"));
    fireEvent.click(screen.getByRole("button", { name: new RegExp(dict.brokers.compareButton) }));

    expect(await screen.findByText(dict.brokers.comparisonTitle)).toBeInTheDocument();
    expect(screen.getAllByText(dict.brokers.lowestBadge).length).toBeGreaterThanOrEqual(2);
  });
});
