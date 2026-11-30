import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type Market = components["schemas"]["Market"];
export type Exchange = components["schemas"]["Exchange"];
export type MarketOverview = components["schemas"]["MarketOverview"];
export type OverviewInstrument = components["schemas"]["OverviewInstrument"];
export type InstrumentListItem = components["schemas"]["InstrumentList"];
export type InstrumentDetail = components["schemas"]["InstrumentDetail"];
export type Quote = components["schemas"]["Quote"];
export type HistoricalPrice = components["schemas"]["HistoricalPrice"];
export type FXRate = components["schemas"]["FXRate"];

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface InstrumentSearchParams {
  search?: string;
  type?: string;
  country?: string;
  exchange?: string;
  currency?: string;
  ordering?: string;
  page?: number;
}

export async function getMarketsOverview(): Promise<MarketOverview | null> {
  try {
    return await apiFetch<MarketOverview>("/markets/overview/", { cache: "no-store" });
  } catch {
    return null;
  }
}

export async function getMarkets(): Promise<Market[]> {
  try {
    return await apiFetch<Market[]>("/markets/", { cache: "no-store" });
  } catch {
    return [];
  }
}

export async function getExchanges(market?: string): Promise<Exchange[]> {
  try {
    const query = market ? `?market=${encodeURIComponent(market)}` : "";
    return await apiFetch<Exchange[]>(`/exchanges/${query}`, { cache: "no-store" });
  } catch {
    return [];
  }
}

export async function searchInstruments(
  params: InstrumentSearchParams = {},
): Promise<PaginatedResponse<InstrumentListItem>> {
  const sp = new URLSearchParams();
  if (params.search) sp.set("search", params.search);
  if (params.type && params.type !== "ALL") sp.set("type", params.type);
  if (params.country) sp.set("country", params.country);
  if (params.exchange) sp.set("exchange", params.exchange);
  if (params.currency) sp.set("currency", params.currency);
  if (params.ordering) sp.set("ordering", params.ordering);
  if (params.page) sp.set("page", String(params.page));

  const qs = sp.toString();
  try {
    return await apiFetch<PaginatedResponse<InstrumentListItem>>(
      `/instruments/${qs ? `?${qs}` : ""}`,
      { cache: "no-store" },
    );
  } catch {
    return { count: 0, next: null, previous: null, results: [] };
  }
}

export async function getInstrumentDetail(idOrSlug: string): Promise<InstrumentDetail | null> {
  try {
    return await apiFetch<InstrumentDetail>(
      `/instruments/${encodeURIComponent(idOrSlug)}/`,
      { cache: "no-store" },
    );
  } catch {
    return null;
  }
}

export async function getInstrumentQuote(idOrSlug: string): Promise<Quote | null> {
  try {
    return await apiFetch<Quote>(
      `/instruments/${encodeURIComponent(idOrSlug)}/quote/`,
      { cache: "no-store" },
    );
  } catch {
    return null;
  }
}

export async function getInstrumentHistory(
  idOrSlug: string,
  interval: "1m" | "1h" | "1d" | "1wk" = "1d",
  range: "1D" | "1W" | "1M" | "3M" | "1Y" | "5Y" | "MAX" = "1M",
): Promise<HistoricalPrice[]> {
  const sp = new URLSearchParams({ interval, range });
  try {
    return await apiFetch<HistoricalPrice[]>(
      `/instruments/${encodeURIComponent(idOrSlug)}/history/?${sp.toString()}`,
      { cache: "no-store" },
    );
  } catch {
    return [];
  }
}
