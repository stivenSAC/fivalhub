"use client";

import * as React from "react";
import type * as echarts from "echarts";
import { CandlestickChart, LineChart, Maximize2, Minimize2 } from "lucide-react";
import { EChartsBox } from "@/components/charts/echarts-box";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { formatCurrency, formatDecimal } from "@/lib/formatters";
import { cn } from "@/lib/utils";
import { getInstrumentHistory, type HistoricalPrice } from "@/services/markets";

const RANGES = ["1D", "1W", "1M", "3M", "1Y", "5Y", "MAX"] as const;
type RangeKey = (typeof RANGES)[number];
type ChartKind = "area" | "candles";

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
  const [chartKind, setChartKind] = React.useState<ChartKind>(isPro ? "candles" : "area");
  const [fullscreen, setFullscreen] = React.useState(false);
  const [history, setHistory] = React.useState<HistoricalPrice[]>(initialHistory);
  const [loading, setLoading] = React.useState(false);

  React.useEffect(() => {
    setChartKind(isPro ? "candles" : "area");
  }, [isPro]);

  React.useEffect(() => {
    if (!fullscreen) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setFullscreen(false);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [fullscreen]);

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
    const textColor = isDark ? "#94a3b8" : "#64748b";
    const gridBorder = isDark ? "rgba(148,163,184,0.12)" : "rgba(15,23,42,0.06)";
    const bullish = "#089981";
    const bearish = "#f23645";
    const refBadgeBg = isDark ? "#334155" : "#4b5563";

    const labels = history.map((item) =>
      range === "1D" ? item.timestamp.slice(11, 16) : item.timestamp.slice(0, 10),
    );
    const closes = history.map((item) => Number(item.close));
    const firstPrice = closes[0];
    const lastPrice = closes[closes.length - 1];
    const isPositive =
      firstPrice !== undefined && lastPrice !== undefined ? lastPrice >= firstPrice : true;
    const trendColor = isPositive ? bullish : bearish;
    const decimals = lastPrice !== undefined && lastPrice < 10 ? 4 : 2;
    const fmtPrice = (val: number) => formatDecimal(val, locale, decimals);

    if (chartKind === "candles") {
      const ohlc = history.map((item) => [
        Number(item.open),
        Number(item.close),
        Number(item.low),
        Number(item.high),
      ]);
      const volumes = history.map((item) => Number(item.volume ?? 0));

      return {
        backgroundColor: "transparent",
        animationDuration: 250,
        tooltip: {
          trigger: "axis",
          axisPointer: {
            type: "cross",
            lineStyle: { color: textColor, type: "dashed", width: 1 },
            crossStyle: { color: textColor, type: "dashed", width: 1 },
            label: {
              backgroundColor: refBadgeBg,
              color: "#ffffff",
              fontSize: 11,
            },
          },
        },
        grid: [
          { left: 12, right: 78, top: 18, height: "62%" },
          { left: 12, right: 78, top: "76%", height: "14%" },
        ],
        xAxis: [
          {
            type: "category",
            data: labels,
            axisLine: { lineStyle: { color: gridBorder } },
            axisTick: { show: false },
            axisLabel: { color: textColor, fontSize: 11 },
          },
          {
            type: "category",
            gridIndex: 1,
            data: labels,
            axisLabel: { show: false },
            axisTick: { show: false },
            axisLine: { lineStyle: { color: gridBorder } },
          },
        ],
        yAxis: [
          {
            type: "value",
            position: "right",
            scale: true,
            splitLine: { lineStyle: { color: gridBorder } },
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: {
              color: textColor,
              fontSize: 11,
              formatter: (val: number) => fmtPrice(val),
            },
          },
          {
            scale: true,
            position: "right",
            gridIndex: 1,
            splitNumber: 2,
            axisLabel: { show: false },
            axisTick: { show: false },
            splitLine: { show: false },
          },
        ],
        dataZoom: [
          { type: "inside", xAxisIndex: [0, 1] },
          { type: "slider", xAxisIndex: [0, 1], height: 16, bottom: 2 },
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
            itemStyle: {
              color: isDark ? "rgba(148,163,184,0.28)" : "rgba(100,116,139,0.22)",
            },
          },
        ],
      };
    }

    const markLines: Array<Record<string, unknown>> = [];
    if (firstPrice !== undefined) {
      markLines.push({
        yAxis: firstPrice,
        lineStyle: {
          type: "dotted",
          color: isDark ? "rgba(148,163,184,0.55)" : "rgba(100,116,139,0.55)",
          width: 1,
        },
        label: {
          show: true,
          position: "end",
          formatter: `${dict.instrument.previousClose}  ${fmtPrice(firstPrice)}`,
          backgroundColor: refBadgeBg,
          color: "#ffffff",
          padding: [3, 6],
          borderRadius: 3,
          fontSize: 10,
          fontWeight: 600,
        },
      });
    }
    if (lastPrice !== undefined) {
      markLines.push({
        yAxis: lastPrice,
        lineStyle: { show: false, opacity: 0 },
        label: {
          show: true,
          position: "end",
          formatter: fmtPrice(lastPrice),
          backgroundColor: trendColor,
          color: "#ffffff",
          padding: [3, 6],
          borderRadius: 3,
          fontSize: 11,
          fontWeight: 700,
        },
      });
    }

    return {
      backgroundColor: "transparent",
      animationDuration: 250,
      tooltip: {
        trigger: "axis",
        backgroundColor: isDark ? "#131c26" : "#ffffff",
        borderColor: isDark ? "#1e293b" : "#e2e8f0",
        textStyle: { color: isDark ? "#f8fafc" : "#0f172a", fontSize: 12 },
        axisPointer: {
          type: "cross",
          lineStyle: { color: textColor, type: "dashed", width: 1 },
          crossStyle: { color: textColor, type: "dashed", width: 1 },
          label: {
            backgroundColor: refBadgeBg,
            color: "#ffffff",
            fontSize: 11,
          },
        },
        formatter: (params: unknown) => {
          const arr = Array.isArray(params) ? params : [params];
          const first = arr[0] as { axisValue?: string; data?: number } | undefined;
          if (!first || typeof first.data !== "number") return "";
          return `<div style="font-variant-numeric:tabular-nums">
            <div style="font-size:11px;opacity:0.75;margin-bottom:2px">${first.axisValue ?? ""}</div>
            <strong style="font-size:13px">${formatCurrency(first.data, currency, locale)}</strong>
          </div>`;
        },
      },
      grid: { left: 8, right: 86, top: 20, bottom: 28 },
      xAxis: {
        type: "category",
        data: labels,
        boundaryGap: false,
        axisLine: { show: false },
        axisTick: { show: false },
        axisLabel: {
          color: textColor,
          fontSize: 11,
          margin: 10,
        },
      },
      yAxis: {
        type: "value",
        position: "right",
        scale: true,
        axisLine: { show: false },
        axisTick: { show: false },
        splitLine: {
          show: true,
          lineStyle: { color: gridBorder, width: 1 },
        },
        axisLabel: {
          color: textColor,
          fontSize: 11,
          margin: 10,
          formatter: (val: number) => fmtPrice(val),
        },
      },
      series: [
        {
          type: "line",
          data: closes,
          smooth: false,
          showSymbol: false,
          symbol: "circle",
          symbolSize: 6,
          itemStyle: { color: trendColor },
          lineStyle: { color: trendColor, width: 1.75 },
          areaStyle: {
            color: {
              type: "linear",
              x: 0,
              y: 0,
              x2: 0,
              y2: 1,
              colorStops: [
                {
                  offset: 0,
                  color: isPositive
                    ? "rgba(8, 153, 129, 0.24)"
                    : "rgba(242, 54, 69, 0.24)",
                },
                {
                  offset: 1,
                  color: isPositive
                    ? "rgba(8, 153, 129, 0.01)"
                    : "rgba(242, 54, 69, 0.01)",
                },
              ],
            },
          },
          markPoint:
            lastPrice !== undefined && labels.length > 0
              ? {
                  symbol: "circle",
                  symbolSize: 7,
                  silent: true,
                  label: { show: false },
                  itemStyle: {
                    color: trendColor,
                    borderColor: isDark ? "#0b1117" : "#ffffff",
                    borderWidth: 2,
                  },
                  data: [{ name: "latest", coord: [labels.length - 1, lastPrice] }],
                }
              : undefined,
          markLine:
            markLines.length > 0
              ? {
                  silent: true,
                  symbol: "none",
                  data: markLines as never,
                }
              : undefined,
        },
      ],
    };
  }, [
    history,
    chartKind,
    isDark,
    currency,
    locale,
    slug,
    range,
    dict.instrument.volume,
    dict.instrument.previousClose,
  ]);

  const chartBody = (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        {/* Timeframe pills */}
        <div className="inline-flex items-center gap-0.5 rounded-[6px] border border-[var(--border)] bg-[var(--background)] p-0.5">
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

        {/* Right controls: Area / Candles + Fullscreen */}
        <div className="flex items-center gap-2">
          <div className="inline-flex items-center rounded-[6px] border border-[var(--border)] bg-[var(--background)] p-0.5">
            <button
              type="button"
              onClick={() => setChartKind("area")}
              className={cn(
                "inline-flex items-center gap-1 rounded-[4px] px-2 py-1 text-xs font-medium transition-colors cursor-pointer",
                chartKind === "area"
                  ? "bg-[var(--surface-muted)] text-[var(--foreground)]"
                  : "text-[var(--muted-foreground)] hover:text-[var(--foreground)]",
              )}
            >
              <LineChart className="h-3.5 w-3.5" />
              {dict.instrument.chartArea}
            </button>
            <button
              type="button"
              onClick={() => setChartKind("candles")}
              className={cn(
                "inline-flex items-center gap-1 rounded-[4px] px-2 py-1 text-xs font-medium transition-colors cursor-pointer",
                chartKind === "candles"
                  ? "bg-[var(--surface-muted)] text-[var(--foreground)]"
                  : "text-[var(--muted-foreground)] hover:text-[var(--foreground)]",
              )}
            >
              <CandlestickChart className="h-3.5 w-3.5" />
              {dict.instrument.chartCandles}
            </button>
          </div>

          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => setFullscreen((prev) => !prev)}
            className="h-8 text-xs"
          >
            {fullscreen ? (
              <>
                <Minimize2 className="h-3.5 w-3.5" />
                {dict.instrument.exitFullscreen}
              </>
            ) : (
              <>
                <Maximize2 className="h-3.5 w-3.5" />
                {dict.instrument.fullscreen}
              </>
            )}
          </Button>
        </div>
      </div>

      {loading ? (
        <div className="h-[360px] w-full animate-pulse rounded-[6px] bg-[var(--surface-muted)]" />
      ) : history.length === 0 ? (
        <div className="flex h-[280px] items-center justify-center rounded-[6px] border border-dashed border-[var(--border)] text-sm text-[var(--muted-foreground)]">
          {dict.instrument.noHistory}
        </div>
      ) : (
        <EChartsBox
          option={option}
          height={fullscreen ? 560 : chartKind === "candles" ? 400 : 360}
        />
      )}
    </div>
  );

  if (fullscreen) {
    return (
      <div
        className="fixed inset-0 z-50 flex flex-col justify-center bg-black/50 p-4 sm:p-8"
        role="dialog"
        aria-modal="true"
        onClick={() => setFullscreen(false)}
      >
        <div
          className="mx-auto w-full max-w-6xl rounded-[10px] border border-[var(--border)] bg-[var(--surface)] p-5 shadow-2xl"
          onClick={(e) => e.stopPropagation()}
        >
          {chartBody}
        </div>
      </div>
    );
  }

  return chartBody;
}
