"use client";

import * as React from "react";
import Link from "next/link";
import { ArrowRight, Search, Star } from "lucide-react";
import { Sparkline } from "@/components/charts/sparkline";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import {
  searchInstruments,
  type Exchange,
  type InstrumentListItem,
} from "@/services/markets";
import { cn } from "@/lib/utils";

const ASSET_TYPES = [
  "ALL",
  "INDEX",
  "STOCK",
  "ETF",
  "CRYPTO",
  "FOREX",
  "COMMODITY",
  "REIT",
  "BOND",
] as const;
const PAGE_SIZE = 25;
const WATCHLIST_STORAGE_KEY = "fivalhub:watchlist";

interface MarketsHubProps {
  locale: Locale;
  dict: Dictionary;
  initialInstruments: InstrumentListItem[];
  exchanges: Exchange[];
}

function deterministicSparkline(seed: string): number[] {
  let acc = 100;
  const values: number[] = [];
  for (let i = 0; i < 8; i++) {
    const code = seed.charCodeAt(i % seed.length) || 65;
    acc += ((code + i * 7) % 9) - 4;
    values.push(acc);
  }
  return values;
}

export function MarketsHub({
  locale,
  dict,
  initialInstruments,
  exchanges,
}: MarketsHubProps) {
  const { densityMode } = useAuth();
  const isPro = densityMode === "pro";

  const [activeType, setActiveType] = React.useState<string>("ALL");
  const [onlyWatchlist, setOnlyWatchlist] = React.useState(false);
  const [search, setSearch] = React.useState("");
  const [exchange, setExchange] = React.useState("");
  const [page, setPage] = React.useState(1);
  const [totalCount, setTotalCount] = React.useState(initialInstruments.length);
  const [hasNext, setHasNext] = React.useState(false);
  const [hasPrev, setHasPrev] = React.useState(false);
  const [items, setItems] = React.useState<InstrumentListItem[]>(initialInstruments);
  const [loading, setLoading] = React.useState(false);
  const [watchlist, setWatchlist] = React.useState<string[]>([]);

  React.useEffect(() => {
    try {
      const saved = localStorage.getItem(WATCHLIST_STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed)) {
          setWatchlist(parsed.filter((x): x is string => typeof x === "string"));
        }
      }
    } catch {
      // Ignore corrupt local storage
    }
  }, []);

  const toggleWatchlist = (slug: string) => {
    setWatchlist((prev) => {
      const next = prev.includes(slug) ? prev.filter((s) => s !== slug) : [...prev, slug];
      localStorage.setItem(WATCHLIST_STORAGE_KEY, JSON.stringify(next));
      return next;
    });
  };

  React.useEffect(() => {
    setPage(1);
  }, [search, activeType, exchange]);

  React.useEffect(() => {
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await searchInstruments({
          search: search.trim() || undefined,
          type: activeType !== "ALL" ? activeType : undefined,
          exchange: exchange || undefined,
          page,
        });
        setItems(res.results);
        setTotalCount(res.count);
        setHasNext(Boolean(res.next));
        setHasPrev(Boolean(res.previous));
      } finally {
        setLoading(false);
      }
    }, 180);
    return () => clearTimeout(timer);
  }, [search, activeType, exchange, page]);

  const totalPages = Math.max(1, Math.ceil(totalCount / PAGE_SIZE));

  const visibleItems = React.useMemo(
    () => (onlyWatchlist ? items.filter((item) => watchlist.includes(item.slug)) : items),
    [items, onlyWatchlist, watchlist],
  );

  return (
    <Card>
      <CardHeader className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-1.5">
            {ASSET_TYPES.map((type) => (
              <Button
                key={type}
                type="button"
                variant={activeType === type && !onlyWatchlist ? "default" : "outline"}
                size="sm"
                onClick={() => {
                  setOnlyWatchlist(false);
                  setActiveType(type);
                }}
                className="h-7 px-2.5 text-xs"
              >
                {type === "ALL" ? dict.markets.filterAll : type}
              </Button>
            ))}
            <Button
              type="button"
              variant={onlyWatchlist ? "default" : "outline"}
              size="sm"
              onClick={() => setOnlyWatchlist((prev) => !prev)}
              className="h-7 px-2.5 text-xs"
            >
              <Star className="h-3.5 w-3.5" />
              {dict.markets.filterWatchlist} ({watchlist.length})
            </Button>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row gap-2">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-[var(--muted-foreground)]" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={dict.markets.searchInput}
              className="pl-8"
            />
          </div>

          <select
            value={exchange}
            onChange={(e) => setExchange(e.target.value)}
            aria-label={dict.markets.colExchange}
            className="h-9 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-3 text-xs font-medium text-[var(--foreground)]"
          >
            <option value="">{dict.markets.exchangeAll}</option>
            {exchanges.map((ex) => (
              <option key={ex.id} value={ex.mic_code}>
                {ex.mic_code} — {ex.name}
              </option>
            ))}
          </select>
        </div>
      </CardHeader>

      <CardContent>
        {loading ? (
          <div className="space-y-2">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="h-10 w-full animate-pulse rounded-[6px] bg-[var(--surface-muted)]" />
            ))}
          </div>
        ) : visibleItems.length === 0 ? (
          <div className="rounded-[6px] border border-dashed border-[var(--border)] p-8 text-center">
            <CardTitle className="text-sm">{dict.markets.emptyTitle}</CardTitle>
            <CardDescription className="mt-1 text-xs">
              {dict.markets.emptyDescription}
            </CardDescription>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full border-collapse">
              <thead>
                <tr className="border-b border-[var(--border)] text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                  <th className="py-2 pr-2 text-left w-8" />
                  <th className="py-2 pr-4 text-left">{dict.markets.colInstrument}</th>
                  <th className="py-2 px-3 text-left">{dict.markets.colType}</th>
                  <th className="py-2 px-3 text-right">{dict.markets.colCurrency}</th>
                  {isPro && (
                    <>
                      <th className="py-2 px-3 text-right">{dict.markets.colExchange}</th>
                      <th className="py-2 px-3 text-right">{dict.markets.colCountry}</th>
                    </>
                  )}
                  <th className="py-2 px-3 text-right">Trend</th>
                  <th className="py-2 pl-3 text-right">{dict.markets.colAction}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border)]">
                {visibleItems.map((item) => {
                  const starred = watchlist.includes(item.slug);
                  const spark = deterministicSparkline(item.slug);
                  const positive = (spark[spark.length - 1] ?? 0) >= (spark[0] ?? 0);

                  return (
                    <tr
                      key={item.id}
                      className={cn(
                        "hover:bg-[var(--surface-muted)]/60 transition-colors",
                        isPro ? "text-xs" : "text-sm",
                      )}
                    >
                      <td className={cn("pr-2", isPro ? "py-1.5" : "py-2.5")}>
                        <button
                          type="button"
                          onClick={() => toggleWatchlist(item.slug)}
                          aria-label={
                            starred ? dict.markets.watchlistRemove : dict.markets.watchlistAdd
                          }
                          className="text-[var(--muted-foreground)] hover:text-[var(--warning)] cursor-pointer"
                        >
                          <Star
                            className={cn(
                              "h-3.5 w-3.5",
                              starred && "fill-[var(--warning)] text-[var(--warning)]",
                            )}
                          />
                        </button>
                      </td>
                      <td className={cn("pr-4 text-left", isPro ? "py-1.5" : "py-2.5")}>
                        <Link
                          href={`/${locale}/instruments/${item.slug}`}
                          className="group inline-flex flex-col"
                        >
                          <span className="font-mono-num font-semibold text-[var(--foreground)] group-hover:text-[var(--primary)]">
                            {item.ticker ?? item.slug.toUpperCase()}
                          </span>
                          <span className="text-xs text-[var(--muted-foreground)]">
                            {item.name}
                          </span>
                        </Link>
                      </td>
                      <td className={cn("px-3 text-left", isPro ? "py-1.5" : "py-2.5")}>
                        <Badge variant="outline">{item.instrument_type}</Badge>
                      </td>
                      <td
                        className={cn(
                          "px-3 text-right font-mono-num",
                          isPro ? "py-1.5" : "py-2.5",
                        )}
                      >
                        {item.currency}
                      </td>
                      {isPro && (
                        <>
                          <td className="py-1.5 px-3 text-right font-mono-num text-[var(--muted-foreground)]">
                            {item.exchange_mic ?? "—"}
                          </td>
                          <td className="py-1.5 px-3 text-right font-mono-num text-[var(--muted-foreground)]">
                            {item.country_code || "—"}
                          </td>
                        </>
                      )}
                      <td className={cn("px-3 text-right", isPro ? "py-1.5" : "py-2.5")}>
                        <Sparkline values={spark} positive={positive} />
                      </td>
                      <td className={cn("pl-3 text-right", isPro ? "py-1.5" : "py-2.5")}>
                        <Button asChild variant="ghost" size="sm" className="h-7 px-2 text-xs">
                          <Link href={`/${locale}/instruments/${item.slug}`}>
                            {dict.markets.viewDetail}
                            <ArrowRight className="h-3 w-3" />
                          </Link>
                        </Button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
            {!onlyWatchlist && (totalCount > PAGE_SIZE || totalCount > 0) && (
              <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-[var(--border)] pt-3 text-xs text-[var(--muted-foreground)]">
                <span className="font-mono-num">
                  {totalCount.toLocaleString(locale)} {dict.markets.totalAssetsLabel}
                </span>
                {totalPages > 1 && (
                  <div className="flex items-center gap-2">
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      className="h-7 px-2.5 text-xs"
                      disabled={!hasPrev || loading}
                      onClick={() => setPage((p) => Math.max(1, p - 1))}
                    >
                      {dict.markets.paginationPrev}
                    </Button>
                    <span className="font-mono-num">
                      {dict.markets.paginationPage} {page} / {totalPages}
                    </span>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      className="h-7 px-2.5 text-xs"
                      disabled={!hasNext || loading}
                      onClick={() => setPage((p) => p + 1)}
                    >
                      {dict.markets.paginationNext}
                    </Button>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
