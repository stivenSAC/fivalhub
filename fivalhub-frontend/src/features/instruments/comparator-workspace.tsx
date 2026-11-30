"use client";

import * as React from "react";
import type * as echarts from "echarts";
import { AlertTriangle, Plus, X } from "lucide-react";
import { EChartsBox } from "@/components/charts/echarts-box";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { formatCurrency, formatDecimal } from "@/lib/formatters";
import {
  compareInstruments,
  type InstrumentComparisonResponse,
} from "@/services/comparisons";

const RANGES = ["1M", "3M", "1Y", "5Y", "MAX"] as const;
type RangeKey = (typeof RANGES)[number];

const SERIES_COLORS = ["#0f766e", "#1e3a8a", "#059669", "#d97706", "#dc2626"];

export function ComparatorWorkspace({ locale, dict }: { locale: Locale; dict: Dictionary }) {
  const { themeMode } = useAuth();
  const [input, setInput] = React.useState("");
  const [selected, setSelected] = React.useState<string[]>([]);
  const [range, setRange] = React.useState<RangeKey>("1M");
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);
  const [result, setResult] = React.useState<InstrumentComparisonResponse | null>(null);

  const isDark = themeMode === "dark";

  const addInstrument = () => {
    const cleaned = input.trim();
    if (!cleaned || selected.includes(cleaned) || selected.length >= 5) return;
    setSelected((prev) => [...prev, cleaned]);
    setInput("");
  };

  const removeInstrument = (value: string) => {
    setSelected((prev) => prev.filter((item) => item !== value));
  };

  const handleCompare = async () => {
    if (selected.length < 2) {
      setError(dict.compare.minTwo);
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const data = await compareInstruments({ instruments: selected, range });
      setResult(data);
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.compare.error));
    } finally {
      setLoading(false);
    }
  };

  const chartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!result) return null;
    const withSeries = result.instruments.filter((i) => i.normalized_series.length > 0);
    if (withSeries.length === 0) return null;

    const textColor = isDark ? "#94a3b8" : "#475569";
    const gridBorder = isDark ? "#1e293b" : "#e2e8f0";
    const dates = withSeries[0]!.normalized_series.map((p) => p.timestamp.slice(0, 10));

    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      legend: { textStyle: { color: textColor, fontSize: 11 } },
      grid: { left: 52, right: 16, top: 34, bottom: 24 },
      xAxis: {
        type: "category",
        data: dates,
        axisLabel: { color: textColor, fontSize: 11 },
      },
      yAxis: {
        type: "value",
        scale: true,
        splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
        axisLabel: { color: textColor, fontSize: 11 },
      },
      series: withSeries.map((inst, idx) => ({
        name: inst.ticker ?? inst.slug,
        type: "line",
        showSymbol: false,
        data: inst.normalized_series.map((p) => Number(p.normalized_value)),
        lineStyle: { color: SERIES_COLORS[idx % SERIES_COLORS.length], width: 2 },
      })),
    };
  }, [result, isDark]);

  return (
    <div className="space-y-5">
      <Card>
        <CardContent className="pt-5 space-y-4">
          <div className="flex flex-col sm:flex-row gap-2">
            <Input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  addInstrument();
                }
              }}
              placeholder={dict.compare.inputPlaceholder}
              className="flex-1"
            />
            <Button type="button" variant="outline" onClick={addInstrument}>
              <Plus className="h-4 w-4" />
              {dict.compare.add}
            </Button>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-1.5">
              {selected.map((slug) => (
                <Badge key={slug} variant="secondary" className="gap-1.5 py-1 px-2.5">
                  <span className="font-mono-num">{slug}</span>
                  <button
                    type="button"
                    onClick={() => removeInstrument(slug)}
                    aria-label={slug}
                    className="cursor-pointer hover:text-[var(--bearish)]"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </Badge>
              ))}
            </div>

            <div className="flex items-center gap-2">
              <select
                value={range}
                onChange={(e) => setRange(e.target.value as RangeKey)}
                className="h-9 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2.5 text-xs font-mono-num"
              >
                {RANGES.map((r) => (
                  <option key={r} value={r}>
                    {r}
                  </option>
                ))}
              </select>
              <Button type="button" onClick={() => void handleCompare()} disabled={loading}>
                {loading ? dict.compare.comparing : dict.compare.run}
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
        </CardContent>
      </Card>

      {result && (
        <>
          {result.mixed_currencies && (
            <div className="flex items-center gap-2 rounded-[6px] border border-[var(--warning)]/40 bg-[var(--warning-bg)] px-3.5 py-2 text-xs text-[var(--warning)]">
              <AlertTriangle className="h-4 w-4 shrink-0" />
              <span>
                {dict.compare.mixedCurrencyWarning}: {result.currencies.join(" / ")}
              </span>
            </div>
          )}

          {chartOption && (
            <Card>
              <CardHeader>
                <CardTitle>{dict.compare.chartTitle}</CardTitle>
              </CardHeader>
              <CardContent>
                <EChartsBox option={chartOption} height={320} />
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader>
              <CardTitle>{dict.compare.tableTitle}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full border-collapse text-sm">
                  <thead>
                    <tr className="border-b border-[var(--border)] text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                      <th className="py-2 pr-4 text-left">{dict.markets.colInstrument}</th>
                      <th className="py-2 px-3 text-left">{dict.markets.colType}</th>
                      <th className="py-2 px-3 text-right">{dict.markets.colCurrency}</th>
                      <th className="py-2 px-3 text-right">{dict.compare.colPrice}</th>
                      <th className="py-2 pl-3 text-right">{dict.compare.colPeriodReturn}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--border)]">
                    {result.instruments.map((inst) => {
                      const ret = inst.period_return_percent
                        ? Number(inst.period_return_percent)
                        : null;
                      return (
                        <tr key={inst.id}>
                          <td className="py-2.5 pr-4">
                            <div className="font-mono-num font-semibold">
                              {inst.ticker ?? inst.slug}
                            </div>
                            <div className="text-xs text-[var(--muted-foreground)]">
                              {inst.name}
                            </div>
                          </td>
                          <td className="py-2.5 px-3">
                            <Badge variant="outline">{inst.instrument_type}</Badge>
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono-num">{inst.currency}</td>
                          <td className="py-2.5 px-3 text-right font-mono-num">
                            {inst.latest_quote
                              ? formatCurrency(
                                  inst.latest_quote.price,
                                  inst.latest_quote.currency,
                                  locale,
                                )
                              : "—"}
                          </td>
                          <td className="py-2.5 pl-3 text-right font-mono-num">
                            {ret !== null ? (
                              <Badge variant={ret >= 0 ? "bullish" : "bearish"}>
                                {ret >= 0 ? "+" : ""}
                                {formatDecimal(ret, locale, 2)}%
                              </Badge>
                            ) : (
                              "—"
                            )}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
