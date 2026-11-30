import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { Sparkline } from "@/components/charts/sparkline";
import { TickerBar } from "@/components/financial/ticker-bar";
import { CommandSearch } from "@/components/navigation/command-search";
import { AuthProvider } from "@/features/auth/auth-provider";
import { MarketsHub } from "@/features/markets/markets-hub";
import { getDictionary } from "@/i18n/config";
import type { InstrumentListItem } from "@/services/markets";

const pushMock = vi.fn();

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: pushMock }),
  usePathname: () => "/es/markets",
}));

const SAMPLE_ITEMS: InstrumentListItem[] = [
  {
    id: "inst-1",
    instrument_type: "STOCK",
    name: "Apple Inc.",
    slug: "apple-inc",
    country_code: "US",
    currency: "USD",
    status: "ACTIVE",
    ticker: "AAPL",
    exchange_mic: "XNAS",
  },
  {
    id: "inst-2",
    instrument_type: "CRYPTO",
    name: "Bitcoin",
    slug: "bitcoin",
    country_code: "",
    currency: "USD",
    status: "ACTIVE",
    ticker: "BTC",
    exchange_mic: null,
  },
];

describe("Phase 3 Markets Hub, TickerBar, Sparkline, and CommandSearch", () => {
  const dict = getDictionary("es");

  beforeEach(() => {
    pushMock.mockReset();
    localStorage.clear();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("MarketsHub filters by watchlist and toggles starred instruments", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({ count: 2, next: null, previous: null, results: SAMPLE_ITEMS }),
      }),
    );

    render(
      <AuthProvider>
        <MarketsHub
          locale="es"
          dict={dict}
          initialInstruments={SAMPLE_ITEMS}
          exchanges={[]}
        />
      </AuthProvider>,
    );

    expect(screen.getByText("AAPL")).toBeInTheDocument();
    expect(screen.getByText("BTC")).toBeInTheDocument();

    // Star AAPL
    const starButtons = screen.getAllByRole("button", { name: dict.markets.watchlistAdd });
    fireEvent.click(starButtons[0]!);

    // Filter by Watchlist
    fireEvent.click(screen.getByRole("button", { name: /Favoritos \(1\)/ }));
    await waitFor(() => {
      expect(screen.getByText("AAPL")).toBeInTheDocument();
      expect(screen.queryByText("BTC")).not.toBeInTheDocument();
    });
  });

  it("CommandSearch opens on Ctrl+K, fetches results, and navigates on click", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({ count: 1, next: null, previous: null, results: [SAMPLE_ITEMS[0]] }),
      }),
    );

    render(<CommandSearch locale="es" dict={dict} />);

    fireEvent.keyDown(window, { key: "k", ctrlKey: true });
    expect(await screen.findByRole("dialog")).toBeInTheDocument();

    const itemBtn = await screen.findByText("Apple Inc.");
    fireEvent.click(itemBtn);
    expect(pushMock).toHaveBeenCalledWith("/es/instruments/apple-inc");
  });

  it("TickerBar renders instrument quotes and FX rates, and Sparkline handles empty data", () => {
    const { container } = render(
      <div>
        <TickerBar
          locale="es"
          instruments={[
            {
              id: "inst-1",
              name: "Apple Inc.",
              slug: "apple-inc",
              instrument_type: "STOCK",
              currency: "USD",
              ticker: "AAPL",
              latest_quote: {
                id: "q-1",
                instrument_id: "inst-1",
                provider_code: "finnhub",
                provider_name: "Finnhub",
                attribution_text: "Finnhub",
                price: "228.45",
                currency: "USD",
                change: "3.20",
                change_percent: "1.42",
                volume: null,
                market_timestamp: "2026-11-29T19:00:00Z",
                received_timestamp: "2026-11-29T19:01:00Z",
                data_status: "DELAYED",
                validation_status: "VALID",
              },
            },
          ]}
          fxRates={[
            {
              id: "fx-1",
              base_currency: "USD",
              quote_currency: "EUR",
              rate: "0.9215",
              timestamp: "2026-11-29T00:00:00Z",
              is_eod: true,
              provider_code: "frankfurter",
            },
          ]}
        />
        <Sparkline values={[100]} />
      </div>,
    );

    expect(screen.getByText("AAPL")).toBeInTheDocument();
    expect(screen.getByText("+1.42%")).toBeInTheDocument();
    expect(screen.getByText("USD/EUR")).toBeInTheDocument();
    expect(container.textContent).toContain("—");
  });
});
