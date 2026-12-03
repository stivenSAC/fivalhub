"use client";

import * as React from "react";
import Link from "next/link";
import type * as echarts from "echarts";
import { EChartsBox } from "@/components/charts/echarts-box";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { formatCurrency, formatDecimal } from "@/lib/formatters";
import {
  createPortfolio,
  deletePortfolio,
  getPortfolioAllocation,
  getPortfolioPerformance,
  getPortfolioPositions,
  listPortfolios,
  listPortfolioTransactions,
  registerPortfolioTransaction,
  type Portfolio,
  type PortfolioAllocation,
  type PortfolioPerformance,
  type PortfolioPosition,
  type PortfolioTransaction,
  type PortfolioType,
  type TransactionType,
} from "@/services/portfolios";

interface PortfoliosWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
}

type AllocDimension = "by_asset" | "by_type" | "by_currency";

export function PortfoliosWorkspace({ locale, dict }: PortfoliosWorkspaceProps) {
  const { user, isLoading: authLoading, baseCurrency, themeMode, densityMode } = useAuth();
  const [activeType, setActiveType] = React.useState<PortfolioType>("VIRTUAL");
  const [portfolios, setPortfolios] = React.useState<Portfolio[]>([]);
  const [selectedId, setSelectedId] = React.useState<string | null>(null);
  const [positions, setPositions] = React.useState<PortfolioPosition[]>([]);
  const [performance, setPerformance] = React.useState<PortfolioPerformance | null>(null);
  const [allocation, setAllocation] = React.useState<PortfolioAllocation | null>(null);
  const [transactions, setTransactions] = React.useState<PortfolioTransaction[]>([]);
  const [allocDim, setAllocDim] = React.useState<AllocDimension>("by_asset");
  const [error, setError] = React.useState<string | null>(null);

  // Create portfolio form
  const [name, setName] = React.useState("");
  const [currency, setCurrency] = React.useState(baseCurrency || "USD");
  const [initialCash, setInitialCash] = React.useState("10000");
  const [benchmarkSlug, setBenchmarkSlug] = React.useState("");
  const [creating, setCreating] = React.useState(false);

  // Register transaction form
  const [txType, setTxType] = React.useState<TransactionType>("BUY");
  const [txInstrumentSlug, setTxInstrumentSlug] = React.useState("");
  const [txQty, setTxQty] = React.useState("1");
  const [txPrice, setTxPrice] = React.useState("100");
  const [txCommission, setTxCommission] = React.useState("0");
  const [txFxRate, setTxFxRate] = React.useState("");
  const [txNotes, setTxNotes] = React.useState("");
  const [txSubmitting, setTxSubmitting] = React.useState(false);

  const isDark = themeMode === "dark";
  const isPro = densityMode === "pro";

  const loadPortfolios = React.useCallback(
    async (type: PortfolioType) => {
      if (!user) return;
      try {
        const list = await listPortfolios(type);
        setPortfolios(list);
        setSelectedId((prev) => {
          if (prev && list.some((p) => p.id === prev)) return prev;
          return list[0]?.id ?? null;
        });
      } catch (err) {
        setError(extractApiErrorMessage(err, dict.portfolios.errorGeneric));
      }
    },
    [user, dict.portfolios.errorGeneric],
  );

  const loadPortfolioDetails = React.useCallback(
    async (id: string) => {
      try {
        const [pos, perf, alloc, txs] = await Promise.all([
          getPortfolioPositions(id),
          getPortfolioPerformance(id),
          getPortfolioAllocation(id),
          listPortfolioTransactions(id),
        ]);
        setPositions(pos);
        setPerformance(perf);
        setAllocation(alloc);
        setTransactions(txs);
      } catch (err) {
        setError(extractApiErrorMessage(err, dict.portfolios.errorGeneric));
      }
    },
    [dict.portfolios.errorGeneric],
  );

  React.useEffect(() => {
    if (!user) {
      setPortfolios([]);
      setSelectedId(null);
      return;
    }
    void loadPortfolios(activeType);
  }, [user, activeType, loadPortfolios]);

  React.useEffect(() => {
    if (!user || !selectedId) {
      setPositions([]);
      setPerformance(null);
      setAllocation(null);
      setTransactions([]);
      return;
    }
    void loadPortfolioDetails(selectedId);
  }, [user, selectedId, loadPortfolioDetails]);

  const handleCreatePortfolio = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    setError(null);
    setCreating(true);
    try {
      const created = await createPortfolio({
        name: name.trim(),
        portfolio_type: activeType,
        base_currency: currency.trim().toUpperCase() || "USD",
        initial_cash: initialCash || "0",
        description: "",
        benchmark_instrument_slug: benchmarkSlug.trim() || null,
      });
      setPortfolios((prev) => [created, ...prev]);
      setSelectedId(created.id);
      setName("");
      setBenchmarkSlug("");
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.portfolios.errorGeneric));
    } finally {
      setCreating(false);
    }
  };

  const handleDeletePortfolio = async (id: string) => {
    setError(null);
    try {
      await deletePortfolio(id);
      const next = portfolios.filter((p) => p.id !== id);
      setPortfolios(next);
      setSelectedId(next[0]?.id ?? null);
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.portfolios.errorGeneric));
    }
  };

  const handleRegisterTx = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedId) return;
    setError(null);
    setTxSubmitting(true);
    try {
      const needsInstrument = ["BUY", "SELL", "DIVIDEND", "SPLIT_ADJUSTMENT"].includes(txType);
      await registerPortfolioTransaction(selectedId, {
        transaction_type: txType,
        instrument_slug: needsInstrument ? txInstrumentSlug.trim() || null : null,
        quantity: needsInstrument ? txQty : "0",
        unit_price: txPrice,
        commission: txCommission || "0",
        exchange_rate_to_base: txFxRate.trim() ? txFxRate.trim() : null,
        notes: txNotes.trim(),
      });
      setTxNotes("");
      await loadPortfolioDetails(selectedId);
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.portfolios.errorGeneric));
    } finally {
      setTxSubmitting(false);
    }
  };

  const selectedPortfolio = portfolios.find((p) => p.id === selectedId) ?? null;
  const activeCurrency = selectedPortfolio?.base_currency ?? baseCurrency;

  const performanceChartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!performance || performance.series.length === 0) return null;
    const textColor = isDark ? "#94a3b8" : "#475569";
    const gridBorder = isDark ? "#1e293b" : "#e2e8f0";
    const hasBenchmark = performance.series.some((pt) => pt.benchmark_return_percent !== null);

    const series: echarts.SeriesOption[] = [
      {
        name: selectedPortfolio?.name ?? dict.portfolios.kpiReturn,
        type: "line",
        data: performance.series.map((pt) => Number(pt.portfolio_return_percent)),
        lineStyle: { color: isDark ? "#14b8a6" : "#0f766e", width: 2 },
        areaStyle: { color: isDark ? "rgba(20,184,166,0.14)" : "rgba(15,118,110,0.10)" },
      },
    ];

    if (hasBenchmark) {
      series.push({
        name: performance.benchmark_name ?? performance.benchmark_slug ?? "Benchmark",
        type: "line",
        data: performance.series.map((pt) =>
          pt.benchmark_return_percent !== null ? Number(pt.benchmark_return_percent) : null,
        ),
        lineStyle: { color: isDark ? "#3b82f6" : "#1e3a8a", width: 1.5, type: "dashed" },
      });
    }

    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      legend: { textStyle: { color: textColor, fontSize: 11 } },
      grid: { left: 52, right: 16, top: 32, bottom: 24 },
      xAxis: {
        type: "category",
        data: performance.series.map((pt) => pt.date),
        axisLabel: { color: textColor, fontSize: 11 },
      },
      yAxis: {
        type: "value",
        splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
        axisLabel: { color: textColor, fontSize: 11, formatter: "{value}%" },
      },
      series,
    };
  }, [performance, isDark, selectedPortfolio?.name, dict.portfolios.kpiReturn]);

  const allocationChartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!allocation) return null;
    const slices = allocation[allocDim];
    if (!slices || slices.length === 0) return null;
    const textColor = isDark ? "#cbd5e1" : "#334155";
    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "item", formatter: "{b}: {c} ({d}%)" },
      legend: { bottom: 0, textStyle: { color: textColor, fontSize: 11 } },
      color: ["#0f766e", "#1e3a8a", "#0d9488", "#2563eb", "#059669", "#64748b"],
      series: [
        {
          type: "pie",
          radius: ["48%", "74%"],
          center: ["50%", "44%"],
          label: { show: false },
          data: slices.map((s) => ({
            name: s.label,
            value: Number(s.value),
          })),
        },
      ],
    };
  }, [allocation, allocDim, isDark]);

  if (authLoading) {
    return (
      <div className="h-40 rounded-[8px] border border-[var(--border)] bg-[var(--surface)] animate-pulse" />
    );
  }

  if (!user) {
    return (
      <Card className="max-w-xl">
        <CardHeader>
          <CardTitle>{dict.portfolios.loginRequiredTitle}</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="text-sm text-[var(--muted-foreground)]">
            {dict.portfolios.loginRequiredBody}
          </p>
          <Button asChild>
            <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[var(--foreground)]">
            {dict.portfolios.title}
          </h1>
          <p className="text-sm text-[var(--muted-foreground)]">{dict.portfolios.subtitle}</p>
        </div>

        <div className="flex items-center gap-2" role="tablist">
          <Button
            type="button"
            role="tab"
            aria-selected={activeType === "VIRTUAL"}
            variant={activeType === "VIRTUAL" ? "default" : "outline"}
            size="sm"
            onClick={() => setActiveType("VIRTUAL")}
          >
            {dict.portfolios.tabVirtual}
          </Button>
          <Button
            type="button"
            role="tab"
            aria-selected={activeType === "PERSONAL"}
            variant={activeType === "PERSONAL" ? "default" : "outline"}
            size="sm"
            onClick={() => setActiveType("PERSONAL")}
          >
            {dict.portfolios.tabPersonal}
          </Button>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
        >
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <Card className="lg:col-span-4">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>{dict.portfolios.createTitle}</CardTitle>
            <Badge variant="outline">
              {activeType === "VIRTUAL"
                ? dict.portfolios.badgeVirtual
                : dict.portfolios.badgePersonal}
            </Badge>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handleCreatePortfolio} className="space-y-3">
              <div className="space-y-1">
                <Label htmlFor="port-name">{dict.portfolios.nameLabel}</Label>
                <Input
                  id="port-name"
                  placeholder={dict.portfolios.namePlaceholder}
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <Label htmlFor="port-ccy">{dict.portfolios.currencyLabel}</Label>
                  <Input
                    id="port-ccy"
                    maxLength={3}
                    value={currency}
                    onChange={(e) => setCurrency(e.target.value.toUpperCase())}
                  />
                </div>
                <div className="space-y-1">
                  <Label htmlFor="port-cash">{dict.portfolios.initialCashLabel}</Label>
                  <Input
                    id="port-cash"
                    value={initialCash}
                    onChange={(e) => setInitialCash(e.target.value)}
                  />
                </div>
              </div>
              <div className="space-y-1">
                <Label htmlFor="port-bench">{dict.portfolios.benchmarkLabel}</Label>
                <Input
                  id="port-bench"
                  placeholder={dict.portfolios.benchmarkPlaceholder}
                  value={benchmarkSlug}
                  onChange={(e) => setBenchmarkSlug(e.target.value)}
                />
              </div>
              <Button type="submit" className="w-full" disabled={creating}>
                {creating ? dict.portfolios.creating : dict.portfolios.createButton}
              </Button>
            </form>

            <div className="pt-3 border-t border-[var(--border)] space-y-1.5">
              {portfolios.length === 0 ? (
                <p className="text-xs text-[var(--muted-foreground)]">{dict.portfolios.emptyList}</p>
              ) : (
                portfolios.map((p) => (
                  <div
                    key={p.id}
                    className={`flex items-center justify-between gap-2 rounded-[6px] border px-3 py-2 text-sm cursor-pointer ${
                      p.id === selectedId
                        ? "border-[var(--primary)] bg-[var(--muted)]"
                        : "border-[var(--border)]"
                    }`}
                    onClick={() => setSelectedId(p.id)}
                  >
                    <div className="min-w-0">
                      <p className="font-medium truncate">{p.name}</p>
                      <p className="text-[11px] text-[var(--muted-foreground)] font-mono-num">
                        {p.base_currency} · {p.portfolio_type}
                      </p>
                    </div>
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onClick={(ev) => {
                        ev.stopPropagation();
                        void handleDeletePortfolio(p.id);
                      }}
                    >
                      {dict.portfolios.deleteButton}
                    </Button>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>

        <div className="lg:col-span-8 space-y-5">
          {selectedPortfolio && performance && (
            <>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <KpiCard
                  label={dict.portfolios.kpiTotalValue}
                  value={formatCurrency(performance.total_value, activeCurrency, locale)}
                  highlight
                />
                <KpiCard
                  label={dict.portfolios.kpiInvested}
                  value={formatCurrency(performance.invested_amount, activeCurrency, locale)}
                />
                <KpiCard
                  label={dict.portfolios.kpiCash}
                  value={formatCurrency(performance.cash_balance, activeCurrency, locale)}
                />
                <KpiCard
                  label={dict.portfolios.kpiUnrealized}
                  value={formatSignedCurrency(performance.unrealized_pnl, activeCurrency, locale)}
                  tone={Number(performance.unrealized_pnl) >= 0 ? "bullish" : "bearish"}
                />
                <KpiCard
                  label={dict.portfolios.kpiRealized}
                  value={formatSignedCurrency(performance.realized_pnl, activeCurrency, locale)}
                  tone={Number(performance.realized_pnl) >= 0 ? "bullish" : "bearish"}
                />
                <KpiCard
                  label={dict.portfolios.kpiReturn}
                  value={`${Number(performance.total_return_percent) >= 0 ? "▲ +" : "▼ "}${formatDecimal(performance.total_return_percent, locale, 2)}%`}
                  tone={Number(performance.total_return_percent) >= 0 ? "bullish" : "bearish"}
                />
              </div>

              <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
                <Card className="xl:col-span-7">
                  <CardHeader>
                    <CardTitle>{dict.portfolios.performanceTitle}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    {performanceChartOption ? (
                      <EChartsBox option={performanceChartOption} height={260} />
                    ) : (
                      <p className="text-xs text-[var(--muted-foreground)]">—</p>
                    )}
                  </CardContent>
                </Card>

                <Card className="xl:col-span-5">
                  <CardHeader className="flex flex-row items-center justify-between gap-2">
                    <CardTitle>{dict.portfolios.allocationTitle}</CardTitle>
                    <div className="flex gap-1">
                      {(
                        [
                          ["by_asset", dict.portfolios.allocByAsset],
                          ["by_type", dict.portfolios.allocByType],
                          ["by_currency", dict.portfolios.allocByCurrency],
                        ] as const
                      ).map(([dim, label]) => (
                        <Button
                          key={dim}
                          type="button"
                          size="sm"
                          variant={allocDim === dim ? "default" : "outline"}
                          className="h-7 px-2 text-[11px]"
                          onClick={() => setAllocDim(dim)}
                        >
                          {label}
                        </Button>
                      ))}
                    </div>
                  </CardHeader>
                  <CardContent>
                    {allocationChartOption ? (
                      <EChartsBox option={allocationChartOption} height={260} />
                    ) : (
                      <p className="text-xs text-[var(--muted-foreground)]">—</p>
                    )}
                  </CardContent>
                </Card>
              </div>

              <Card>
                <CardHeader>
                  <CardTitle>{dict.portfolios.positionsTitle}</CardTitle>
                </CardHeader>
                <CardContent className="overflow-x-auto">
                  {positions.length === 0 ? (
                    <p className="text-xs text-[var(--muted-foreground)]">
                      {dict.portfolios.positionsEmpty}
                    </p>
                  ) : (
                    <table className="w-full text-left border-collapse">
                      <thead>
                        <tr className="border-b border-[var(--border)] text-[11px] text-[var(--muted-foreground)]">
                          <th className="py-2 pr-3 font-medium">{dict.portfolios.colAsset}</th>
                          <th className="py-2 px-2 text-right font-medium">{dict.portfolios.colQty}</th>
                          <th className="py-2 px-2 text-right font-medium">{dict.portfolios.colAvgCost}</th>
                          <th className="py-2 px-2 text-right font-medium">{dict.portfolios.colPrice}</th>
                          {isPro && (
                            <th className="py-2 px-2 text-right font-medium">{dict.portfolios.colFx}</th>
                          )}
                          <th className="py-2 px-2 text-right font-medium">{dict.portfolios.colMarketValue}</th>
                          <th className="py-2 pl-2 text-right font-medium">{dict.portfolios.colUnrealized}</th>
                          {isPro && (
                            <th className="py-2 pl-2 text-right font-medium">{dict.portfolios.colRealized}</th>
                          )}
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[var(--border)]">
                        {positions.map((pos) => (
                          <tr
                            key={pos.instrument_id}
                            className={isPro ? "text-xs" : "text-sm"}
                          >
                            <td className={isPro ? "py-1.5 pr-3" : "py-2.5 pr-3"}>
                              <div className="font-semibold">{pos.ticker}</div>
                              <div className="text-[11px] text-[var(--muted-foreground)]">
                                {pos.instrument_name} · {pos.instrument_currency}
                              </div>
                            </td>
                            <td className="px-2 text-right font-mono-num">
                              {formatDecimal(pos.quantity, locale, 4)}
                            </td>
                            <td className="px-2 text-right font-mono-num">
                              {formatCurrency(pos.average_cost, activeCurrency, locale)}
                            </td>
                            <td className="px-2 text-right font-mono-num">
                              {pos.current_price
                                ? formatCurrency(pos.current_price, pos.instrument_currency, locale)
                                : "—"}
                            </td>
                            {isPro && (
                              <td className="px-2 text-right font-mono-num">
                                {pos.fx_rate_to_base
                                  ? formatDecimal(pos.fx_rate_to_base, locale, 4)
                                  : "—"}
                              </td>
                            )}
                            <td className="px-2 text-right font-mono-num">
                              {pos.market_value
                                ? formatCurrency(pos.market_value, activeCurrency, locale)
                                : "—"}
                            </td>
                            <td
                              className={`pl-2 text-right font-mono-num ${
                                pos.unrealized_pnl === null
                                  ? "text-[var(--muted-foreground)]"
                                  : Number(pos.unrealized_pnl) >= 0
                                    ? "text-[var(--bullish)]"
                                    : "text-[var(--bearish)]"
                              }`}
                            >
                              {pos.unrealized_pnl !== null
                                ? formatSignedCurrency(pos.unrealized_pnl, activeCurrency, locale)
                                : "—"}
                            </td>
                            {isPro && (
                              <td className="pl-2 text-right font-mono-num">
                                {formatSignedCurrency(pos.realized_pnl, activeCurrency, locale)}
                              </td>
                            )}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )}
                </CardContent>
              </Card>

              <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
                <Card className="xl:col-span-5">
                  <CardHeader>
                    <CardTitle>{dict.portfolios.txFormTitle}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <form onSubmit={handleRegisterTx} className="space-y-3">
                      <div className="space-y-1">
                        <Label htmlFor="tx-type">{dict.portfolios.txType}</Label>
                        <select
                          id="tx-type"
                          value={txType}
                          onChange={(e) => setTxType(e.target.value as TransactionType)}
                          className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-3 text-sm"
                        >
                          <option value="BUY">BUY</option>
                          <option value="SELL">SELL</option>
                          <option value="DIVIDEND">DIVIDEND</option>
                          <option value="DEPOSIT">DEPOSIT</option>
                          <option value="WITHDRAWAL">WITHDRAWAL</option>
                          <option value="FEE">FEE</option>
                          <option value="SPLIT_ADJUSTMENT">SPLIT_ADJUSTMENT</option>
                        </select>
                      </div>
                      {["BUY", "SELL", "DIVIDEND", "SPLIT_ADJUSTMENT"].includes(txType) && (
                        <div className="space-y-1">
                          <Label htmlFor="tx-inst">{dict.portfolios.txInstrumentSlug}</Label>
                          <Input
                            id="tx-inst"
                            placeholder={dict.portfolios.txInstrumentPlaceholder}
                            value={txInstrumentSlug}
                            onChange={(e) => setTxInstrumentSlug(e.target.value)}
                          />
                        </div>
                      )}
                      <div className="grid grid-cols-2 gap-3">
                        <div className="space-y-1">
                          <Label htmlFor="tx-qty">{dict.portfolios.txQuantity}</Label>
                          <Input
                            id="tx-qty"
                            value={txQty}
                            onChange={(e) => setTxQty(e.target.value)}
                          />
                        </div>
                        <div className="space-y-1">
                          <Label htmlFor="tx-price">{dict.portfolios.txUnitPrice}</Label>
                          <Input
                            id="tx-price"
                            value={txPrice}
                            onChange={(e) => setTxPrice(e.target.value)}
                          />
                        </div>
                      </div>
                      <div className="grid grid-cols-2 gap-3">
                        <div className="space-y-1">
                          <Label htmlFor="tx-comm">{dict.portfolios.txCommission}</Label>
                          <Input
                            id="tx-comm"
                            value={txCommission}
                            onChange={(e) => setTxCommission(e.target.value)}
                          />
                        </div>
                        <div className="space-y-1">
                          <Label htmlFor="tx-fx">{dict.portfolios.txFxRate}</Label>
                          <Input
                            id="tx-fx"
                            value={txFxRate}
                            onChange={(e) => setTxFxRate(e.target.value)}
                          />
                        </div>
                      </div>
                      <div className="space-y-1">
                        <Label htmlFor="tx-notes">{dict.portfolios.txNotes}</Label>
                        <Input
                          id="tx-notes"
                          value={txNotes}
                          onChange={(e) => setTxNotes(e.target.value)}
                        />
                      </div>
                      <Button type="submit" className="w-full" disabled={txSubmitting}>
                        {txSubmitting ? dict.portfolios.txSubmitting : dict.portfolios.txSubmit}
                      </Button>
                    </form>
                  </CardContent>
                </Card>

                <Card className="xl:col-span-7">
                  <CardHeader>
                    <CardTitle>{dict.portfolios.txHistoryTitle}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    {transactions.length === 0 ? (
                      <p className="text-xs text-[var(--muted-foreground)]">
                        {dict.portfolios.txEmpty}
                      </p>
                    ) : (
                      <ul className="divide-y divide-[var(--border)]">
                        {transactions.map((tx) => (
                          <li key={tx.id} className="py-2 flex items-center justify-between gap-2 text-xs">
                            <div>
                              <span className="font-semibold">{tx.transaction_type}</span>{" "}
                              <span>{tx.instrument_name ?? activeCurrency}</span>
                              <p className="text-[11px] text-[var(--muted-foreground)] font-mono-num">
                                {new Date(tx.transaction_date).toLocaleDateString(locale)}
                              </p>
                            </div>
                            <div className="text-right font-mono-num">
                              <div>
                                {formatDecimal(tx.quantity, locale, 4)} @{" "}
                                {formatCurrency(tx.unit_price, tx.currency, locale)}
                              </div>
                              {Number(tx.commission) > 0 && (
                                <div className="text-[11px] text-[var(--muted-foreground)]">
                                  Fee: {formatCurrency(tx.commission, tx.currency, locale)}
                                </div>
                              )}
                            </div>
                          </li>
                        ))}
                      </ul>
                    )}
                  </CardContent>
                </Card>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

function formatSignedCurrency(value: string, currency: string, locale: Locale): string {
  const num = Number(value);
  const formatted = formatCurrency(value, currency, locale);
  if (num > 0) return `▲ +${formatted}`;
  if (num < 0) return `▼ ${formatted}`;
  return formatted;
}

function KpiCard({
  label,
  value,
  highlight = false,
  tone,
}: {
  label: string;
  value: string;
  highlight?: boolean;
  tone?: "bullish" | "bearish";
}) {
  const colorClass =
    tone === "bullish"
      ? "text-[var(--bullish)]"
      : tone === "bearish"
        ? "text-[var(--bearish)]"
        : highlight
          ? "text-[var(--primary)]"
          : "text-[var(--foreground)]";

  return (
    <div className="rounded-[6px] border border-[var(--border)] bg-[var(--surface)] p-3">
      <p className="text-[11px] font-medium text-[var(--muted-foreground)]">{label}</p>
      <p className={`mt-1 text-base font-bold font-mono-num ${colorClass}`}>{value}</p>
    </div>
  );
}
