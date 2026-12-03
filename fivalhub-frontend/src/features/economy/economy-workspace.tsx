"use client";

import * as React from "react";
import type * as echarts from "echarts";
import { EChartsBox } from "@/components/charts/echarts-box";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { formatDecimal } from "@/lib/formatters";
import {
  getEconomicIndicatorHistory,
  listEconomicIndicators,
  listEconomyCountries,
  type EconomicIndicator,
  type EconomicIndicatorHistory,
  type EconomyCountry,
} from "@/services/economy";

interface EconomyWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
}

export function EconomyWorkspace({ locale, dict }: EconomyWorkspaceProps) {
  const { themeMode } = useAuth();
  const [countries, setCountries] = React.useState<EconomyCountry[]>([]);
  const [selectedCountry, setSelectedCountry] = React.useState<string>("");
  const [indicators, setIndicators] = React.useState<EconomicIndicator[]>([]);
  const [selectedIndicatorId, setSelectedIndicatorId] = React.useState<string | null>(null);
  const [history, setHistory] = React.useState<EconomicIndicatorHistory | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  const isDark = themeMode === "dark";

  React.useEffect(() => {
    let cancelled = false;
    listEconomyCountries()
      .then((rows) => {
        if (!cancelled) setCountries(rows);
      })
      .catch(() => {
        if (!cancelled) setCountries([]);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  React.useEffect(() => {
    let cancelled = false;
    setError(null);
    listEconomicIndicators(selectedCountry ? { country_code: selectedCountry } : undefined)
      .then((rows) => {
        if (cancelled) return;
        setIndicators(rows);
        const first = rows[0];
        setSelectedIndicatorId((prev) => {
          if (prev && rows.some((r) => r.id === prev)) return prev;
          return first ? first.id : null;
        });
      })
      .catch((err) => {
        if (!cancelled) setError(extractApiErrorMessage(err, dict.economy.errorGeneric));
      });
    return () => {
      cancelled = true;
    };
  }, [selectedCountry, dict.economy.errorGeneric]);

  React.useEffect(() => {
    if (!selectedIndicatorId) {
      setHistory(null);
      return;
    }
    let cancelled = false;
    getEconomicIndicatorHistory(selectedIndicatorId)
      .then((data) => {
        if (!cancelled) setHistory(data);
      })
      .catch((err) => {
        if (!cancelled) setError(extractApiErrorMessage(err, dict.economy.errorGeneric));
      });
    return () => {
      cancelled = true;
    };
  }, [selectedIndicatorId, dict.economy.errorGeneric]);

  const chartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!history || history.observations.length === 0) return null;
    const textColor = isDark ? "#94a3b8" : "#475569";
    const gridBorder = isDark ? "#1e293b" : "#e2e8f0";
    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      grid: { left: 56, right: 16, top: 24, bottom: 28 },
      xAxis: {
        type: "category",
        data: history.observations.map((o) => o.period_date),
        axisLabel: { color: textColor, fontSize: 11 },
      },
      yAxis: {
        type: "value",
        splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
        axisLabel: { color: textColor, fontSize: 11 },
      },
      series: [
        {
          name: `${history.indicator.name} (${history.indicator.unit})`,
          type: "line",
          data: history.observations.map((o) => Number(o.value)),
          lineStyle: { color: isDark ? "#14b8a6" : "#0f766e", width: 2 },
          areaStyle: { color: isDark ? "rgba(20,184,166,0.14)" : "rgba(15,118,110,0.10)" },
        },
      ],
    };
  }, [history, isDark]);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-[var(--foreground)]">
          {dict.economy.title}
        </h1>
        <p className="text-sm text-[var(--muted-foreground)]">{dict.economy.subtitle}</p>
      </div>

      <div className="flex flex-wrap items-center gap-1.5" role="tablist">
        <Button
          type="button"
          role="tab"
          aria-selected={selectedCountry === ""}
          size="sm"
          variant={selectedCountry === "" ? "default" : "outline"}
          onClick={() => setSelectedCountry("")}
        >
          {dict.economy.allCountries}
        </Button>
        {countries.map((c) => (
          <Button
            key={c.country_code}
            type="button"
            role="tab"
            aria-selected={selectedCountry === c.country_code}
            size="sm"
            variant={selectedCountry === c.country_code ? "default" : "outline"}
            onClick={() => setSelectedCountry(c.country_code)}
          >
            {c.country_code} ({c.indicators_count})
          </Button>
        ))}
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
        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle>{dict.economy.indicatorsTitle}</CardTitle>
          </CardHeader>
          <CardContent className="overflow-x-auto">
            {indicators.length === 0 ? (
              <p className="text-xs text-[var(--muted-foreground)]">
                {dict.economy.emptyIndicators}
              </p>
            ) : (
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-[var(--border)] text-[11px] text-[var(--muted-foreground)]">
                    <th className="py-2 pr-2 font-medium">{dict.economy.colIndicator}</th>
                    <th className="py-2 px-2 font-medium">{dict.economy.colCountry}</th>
                    <th className="py-2 px-2 text-right font-medium">{dict.economy.colLatest}</th>
                    <th className="py-2 px-2 text-right font-medium">{dict.economy.colPeriod}</th>
                    <th className="py-2 pl-2 text-right font-medium">{dict.economy.colSource}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border)] text-xs">
                  {indicators.map((ind) => (
                    <tr
                      key={ind.id}
                      onClick={() => setSelectedIndicatorId(ind.id)}
                      className={`cursor-pointer ${
                        ind.id === selectedIndicatorId ? "bg-[var(--muted)]" : ""
                      }`}
                    >
                      <td className="py-2 pr-2">
                        <div className="font-semibold">{ind.name}</div>
                        <div className="text-[11px] text-[var(--muted-foreground)] font-mono-num">
                          {ind.code} · {ind.frequency}
                        </div>
                      </td>
                      <td className="px-2 font-mono-num">{ind.country_code}</td>
                      <td className="px-2 text-right font-mono-num font-semibold">
                        {ind.latest_value !== null
                          ? `${formatDecimal(ind.latest_value, locale, 2)} ${ind.unit}`
                          : "—"}
                      </td>
                      <td className="px-2 text-right font-mono-num">
                        {ind.latest_period_date ?? "—"}
                      </td>
                      <td className="pl-2 text-right">
                        <Badge variant="outline">{ind.source_name}</Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </CardContent>
        </Card>

        <Card className="lg:col-span-6">
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <CardTitle>
              {history ? `${history.indicator.name} (${history.indicator.country_code})` : dict.economy.historyTitle}
            </CardTitle>
            {history && <Badge variant="outline">{history.indicator.attribution_text}</Badge>}
          </CardHeader>
          <CardContent className="space-y-3">
            {history ? (
              <>
                {history.indicator.description && (
                  <p className="text-xs text-[var(--muted-foreground)]">
                    {history.indicator.description}
                  </p>
                )}
                {chartOption ? (
                  <EChartsBox option={chartOption} height={280} />
                ) : (
                  <p className="text-xs text-[var(--muted-foreground)]">—</p>
                )}
                {history.indicator.latest_publication_date && (
                  <p className="text-[11px] text-[var(--muted-foreground)] font-mono-num">
                    {dict.economy.publishedLabel}: {history.indicator.latest_publication_date} ·{" "}
                    {history.indicator.source_name}
                  </p>
                )}
              </>
            ) : (
              <p className="text-xs text-[var(--muted-foreground)]">{dict.economy.selectHint}</p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
