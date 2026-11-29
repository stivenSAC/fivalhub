"use client";

import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { formatCurrency } from "@/lib/formatters";
import { cn } from "@/lib/utils";

interface SampleInstrument {
  symbol: string;
  name: string;
  price: string;
  changePct: number;
  volume: string;
  pe: string | null;
  volatility: string;
  drawdown: string;
}

const SAMPLE_INSTRUMENTS: SampleInstrument[] = [
  {
    symbol: "AAPL",
    name: "Apple Inc.",
    price: "228.45",
    changePct: 1.42,
    volume: "48.2M",
    pe: "31.4",
    volatility: "19.8%",
    drawdown: "-8.4%",
  },
  {
    symbol: "MSFT",
    name: "Microsoft Corp.",
    price: "418.90",
    changePct: -0.64,
    volume: "21.7M",
    pe: "34.1",
    volatility: "17.2%",
    drawdown: "-6.1%",
  },
  {
    symbol: "BTC-USD",
    name: "Bitcoin",
    price: "94210.50",
    changePct: 2.85,
    volume: "34.9B",
    pe: null,
    volatility: "46.5%",
    drawdown: "-14.2%",
  },
];

export function DensityPreview({ locale, dict }: { locale: Locale; dict: Dictionary }) {
  const { densityMode, baseCurrency } = useAuth();
  const isPro = densityMode === "pro";

  return (
    <Card>
      <CardHeader className="flex flex-row items-start justify-between gap-4">
        <div>
          <CardTitle>{dict.home.densityCardTitle}</CardTitle>
          <CardDescription>
            {isPro ? dict.home.densityProDesc : dict.home.densityEssentialDesc}
          </CardDescription>
        </div>
        <Badge variant="warning">{dict.home.sampleBadge}</Badge>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <table className="w-full border-collapse">
            <thead>
              <tr className="border-b border-[var(--border)] text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                <th className="py-2 pr-4 text-left">Ticker</th>
                <th className="py-2 px-3 text-right">{dict.home.kpiPrice}</th>
                <th className="py-2 px-3 text-right">{dict.home.kpiChange}</th>
                {isPro && (
                  <>
                    <th className="py-2 px-3 text-right">{dict.home.kpiVolume}</th>
                    <th className="py-2 px-3 text-right">{dict.home.kpiPe}</th>
                    <th className="py-2 px-3 text-right">{dict.home.kpiVolatility}</th>
                    <th className="py-2 pl-3 text-right">{dict.home.kpiDrawdown}</th>
                  </>
                )}
              </tr>
            </thead>
            <tbody className="divide-y divide-[var(--border)]">
              {SAMPLE_INSTRUMENTS.map((row) => {
                const bullish = row.changePct >= 0;
                const formattedChange = `${bullish ? "+" : ""}${row.changePct.toFixed(2)}%`;
                return (
                  <tr
                    key={row.symbol}
                    className={cn(
                      "hover:bg-[var(--surface-muted)]/60 transition-colors",
                      isPro ? "text-xs" : "text-sm",
                    )}
                  >
                    <td className={cn("pr-4 text-left", isPro ? "py-1.5" : "py-3")}>
                      <div className="font-semibold text-[var(--foreground)]">{row.symbol}</div>
                      <div className="text-xs text-[var(--muted-foreground)]">{row.name}</div>
                    </td>
                    <td
                      className={cn(
                        "px-3 text-right font-mono-num font-medium",
                        isPro ? "py-1.5" : "py-3",
                      )}
                    >
                      {formatCurrency(row.price, baseCurrency, locale)}
                    </td>
                    <td className={cn("px-3 text-right", isPro ? "py-1.5" : "py-3")}>
                      <Badge variant={bullish ? "bullish" : "bearish"}>
                        {bullish ? (
                          <ArrowUpRight className="h-3 w-3" />
                        ) : (
                          <ArrowDownRight className="h-3 w-3" />
                        )}
                        {formattedChange}
                      </Badge>
                    </td>
                    {isPro && (
                      <>
                        <td className="py-1.5 px-3 text-right font-mono-num text-[var(--muted-foreground)]">
                          {row.volume}
                        </td>
                        <td className="py-1.5 px-3 text-right font-mono-num text-[var(--muted-foreground)]">
                          {row.pe ?? dict.home.notAvailable}
                        </td>
                        <td className="py-1.5 px-3 text-right font-mono-num text-[var(--muted-foreground)]">
                          {row.volatility}
                        </td>
                        <td className="py-1.5 pl-3 text-right font-mono-num text-[var(--bearish)]">
                          {row.drawdown}
                        </td>
                      </>
                    )}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
}
