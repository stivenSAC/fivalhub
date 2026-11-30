"use client";

import * as React from "react";
import type * as echarts from "echarts";
import { EChartsBox } from "@/components/charts/echarts-box";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { formatCurrency } from "@/lib/formatters";
import { getInstrumentHistory, type HistoricalPrice } from "@/services/markets";
import { cn } from "@/lib/utils";

const RANGES = ["1D", "1W", "1M", "3M", "1Y", "5Y", "MAX"] as const;
type RangeKey = (typeof RANGES)[number];

interface InstrumentChartProps {
  slug: string;
  currency: string;
  locale: Locale;
  dict: Dictionary;
  initialHistory: HistoricalPrice[];
}

export function InstrumentChart({
  slug,
  currency,
  locale,
  dict,
  initialHistory,
}: InstrumentChartProps) {
  const { densityMode, themeMode } = useAuth();
  const isPro = densityMode === "pro";

  const [range, setRange] = React.useState<RangeKey>("1M");
  const [history, setHistory] = React.useState<HistoricalPrice[]>(initialHistory);
  const [loading, setLoading] = React.useState(false);

  const handleRangeChange = async (nextRange: RangeKey) => {
    setRange(nextRange);
    setLoading(true);
    try {
      const interval = nextRange === "1D" ? "1h" : "1d";
      const data = await getInstrumentHistory(slug, interval, nextRange);
      setHistory(data);
    } finally {
      setLoading(false);
    }
  };

  const isDark =
    themeMode === "dark" ||
    (themeMode === "system" &&
      typeof window !== "undefined" &&
      window.matchMedia?.("(prefers-color-scheme: dark)").matches);

  const option = React.useMemo<echarts.EChartsOption>(() => {
    const textColor = isDark ? "#94a3b8" : "#475569";
    const gridBorder = isDark ? "#1e293b" : "#e2e8f0";
    const primary = isDark ? "#14b8a6" : "#0f766e";
    const bullish = isDark ? "#22c55e" : "#16a34a";
    const bearish = isDark ? "#ef4444" : "#dc2626";

    const dates = history.map((item) => item.timestamp.slice(0, 10));
    const closes = history.map((item) => Number(item.close));
    const firstPrice = closes[0];

    if (isPro) {
      const ohlc = history.map((item) => [
        Number(item.open),
        Number(item.close),
        Number(item.low),
        Number(item.high),
      ]);
      const volumes = history.map((item) => Number(item.volume ?? 0));

      return {
        backgroundColor: "transparent",
        tooltip: {
          trigger: "axis",
          axisPointer: { type: "cross" },
        },
        grid: [
          { left: 56, right: 16, top: 18, height: "58%" },
          { left: 56, right: 16, top: "74%", height: "16%" },
        ],
        xAxis: [
          {
            type: "category",
            data: dates,
            axisLine: { lineStyle: { color: gridBorder } },
            axisLabel: { color: textColor, fontSize: 11 },
          },
          {
            type: "category",
            gridIndex: 1,
            data: dates,
            axisLabel: { show: false },
            axisLine: { lineStyle: { color: gridBorder } },
          },
        ],
        yAxis: [
          {
            scale: true,
            splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
            axisLabel: { color: textColor, fontSize: 11 },
          },
          {
            scale: true,
            gridIndex: 1,
            splitNumber: 2,
            axisLabel: { show: false },
            splitLine: { show: false },
          },
        ],
        dataZoom: [
          { type: "inside", xAxisIndex: [0, 1] },
          { type: "slider", xAxisIndex: [0, 1], height: 18, bottom: 2 },
        ],
        series: [
          {
            name: slug.toUpperCase(),
            type: "candlestick",
            data: ohlc,
            itemStyle: {
              color: bullish,
              color0: bearish,
              borderColor: bullish,
              borderColor0: bearish,
            },
          },
          {
            name: dict.instrument.volume,
            type: "bar",
            xAxisIndex: 1,
            yAxisIndex: 1,
            data: volumes,
            itemStyle: { color: isDark ? "rgba(148,163,184,0.3)" : "rgba(71,85,105,0.22)" },
          },
        ],
      };
    }

    return {
      backgroundColor: "transparent",
      tooltip: {
        trigger: "axis",
        formatter: (params: unknown) => {
          const arr = Array.isArray(params) ? params : [params];
          const first = arr[0] as { axisValue?: string; data?: number } | undefined;
          if (!first || typeof first.data !== "number") return "";
          return `${first.axisValue ?? ""}<br/><strong>${formatCurrency(first.data, currency, locale)}</strong>`;
        },
      },
      grid: { left: 56, right: 16, top: 18, bottom: 28 },
      xAxis: {
        type: "category",
        data: dates,
        boundaryGap: false,
        axisLine: { lineStyle: { color: gridBorder } },
        axisLabel: { color: textColor, fontSize: 11 },
      },
      yAxis: {
        type: "value",
        scale: true,
        splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
        axisLabel: { color: textColor, fontSize: 11 },
      },
      series: [
        {
          type: "line",
          data: closes,
          smooth: false,
          showSymbol: false,
          lineStyle: { color: primary, width: 2 },
          areaStyle: {
            color: isDark ? "rgba(20, 184, 166, 0.14)" : "rgba(15, 118, 110, 0.10)",
          },
          markLine:
            firstPrice !== undefined
              ? {
                  silent: true,
                  symbol: "none",
                  lineStyle: { type: "dashed", color: textColor, opacity: 0.6 },
                  data: [{ yAxis: firstPrice }],
                }
              : undefined,
        },
      ],
    };
  }, [history, isPro, isDark, currency, locale, slug, dict.instrument.volume]);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex items-center gap-1 rounded-[6px] border border-[var(--border)] bg-[var(--background)] p-0.5">
          {RANGES.map((r) => (
            <Button
              key={r}
              type="button"
              variant="ghost"
              size="sm"
              onClick={() => void handleRangeChange(r)}
              className={cn(
                "h-7 px-2.5 text-xs font-mono-num",
                range === r &&
                  "bg-[var(--primary)] text-[var(--primary-foreground)] hover:bg-[var(--primary-hover)] hover:text-[var(--primary-foreground)]",
              )}
            >
              {r}
            </Button>
          ))}
        </div>
        <span className="text-xs text-[var(--muted-foreground)]">
          {isPro ? dict.instrument.chartModePro : dict.instrument.chartModeEssential}
        </span>
      </div>

      {loading ? (
        <div className="h-[340px] w-full animate-pulse rounded-[6px] bg-[var(--surface-muted)]" />
      ) : history.length === 0 ? (
        <div className="flex h-[260px] items-center justify-center rounded-[6px] border border-dashed border-[var(--border)] text-sm text-[var(--muted-foreground)]">
          {dict.instrument.noHistory}
        </div>
      ) : (
        <EChartsBox option={option} height={isPro ? 380 : 320} />
      )}
    </div>
  );
}
