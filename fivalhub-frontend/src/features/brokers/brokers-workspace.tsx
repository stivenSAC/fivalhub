"use client";

import * as React from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { formatCurrency, formatDecimal } from "@/lib/formatters";
import {
  compareBrokers,
  listBrokers,
  type Broker,
  type BrokerComparisonResponse,
} from "@/services/brokers";

interface BrokersWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
}

export function BrokersWorkspace({ locale, dict }: BrokersWorkspaceProps) {
  const [country, setCountry] = React.useState("");
  const [search, setSearch] = React.useState("");
  const [brokers, setBrokers] = React.useState<Broker[]>([]);
  const [selectedSlugs, setSelectedSlugs] = React.useState<string[]>([]);
  const [comparison, setComparison] = React.useState<BrokerComparisonResponse | null>(null);
  const [comparing, setComparing] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    let cancelled = false;
    setError(null);
    listBrokers({
      country: country.trim() || undefined,
      q: search.trim() || undefined,
    })
      .then((rows) => {
        if (!cancelled) setBrokers(rows);
      })
      .catch((err) => {
        if (!cancelled) setError(extractApiErrorMessage(err, dict.brokers.errorGeneric));
      });
    return () => {
      cancelled = true;
    };
  }, [country, search, dict.brokers.errorGeneric]);

  const toggleSelect = (slug: string) => {
    setSelectedSlugs((prev) => {
      if (prev.includes(slug)) return prev.filter((s) => s !== slug);
      if (prev.length >= 5) return prev;
      return [...prev, slug];
    });
  };

  const handleCompare = async () => {
    setError(null);
    if (selectedSlugs.length < 2) {
      setError(dict.brokers.minTwo);
      return;
    }
    setComparing(true);
    try {
      const res = await compareBrokers({
        brokers: selectedSlugs,
        country_code: country.trim() || null,
      });
      setComparison(res);
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.brokers.errorGeneric));
    } finally {
      setComparing(false);
    }
  };

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-[var(--foreground)]">
          {dict.brokers.title}
        </h1>
        <p className="text-sm text-[var(--muted-foreground)]">{dict.brokers.subtitle}</p>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <Input
            aria-label={dict.brokers.countryPlaceholder}
            placeholder={dict.brokers.countryPlaceholder}
            value={country}
            maxLength={3}
            onChange={(e) => setCountry(e.target.value.toUpperCase())}
            className="w-40 font-mono-num"
          />
          <Input
            aria-label={dict.brokers.searchPlaceholder}
            placeholder={dict.brokers.searchPlaceholder}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-56"
          />
        </div>
        <Button type="button" size="sm" onClick={() => void handleCompare()} disabled={comparing}>
          {comparing
            ? dict.brokers.comparing
            : `${dict.brokers.compareButton} (${selectedSlugs.length})`}
        </Button>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
        >
          {error}
        </div>
      )}

      <Card>
        <CardContent className="pt-5 overflow-x-auto">
          {brokers.length === 0 ? (
            <p className="text-xs text-[var(--muted-foreground)]">{dict.brokers.empty}</p>
          ) : (
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-[var(--border)] text-[11px] text-[var(--muted-foreground)]">
                  <th className="py-2 pr-2 w-8" />
                  <th className="py-2 pr-3 font-medium">{dict.brokers.colBroker}</th>
                  <th className="py-2 px-2 font-medium">{dict.brokers.colRegulators}</th>
                  <th className="py-2 px-2 text-right font-medium">{dict.brokers.colMinDeposit}</th>
                  <th className="py-2 px-2 text-right font-medium">{dict.brokers.colCommission}</th>
                  <th className="py-2 pl-2 text-right font-medium">{dict.brokers.colFxFee}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border)] text-xs">
                {brokers.map((b) => (
                  <tr key={b.id}>
                    <td className="py-2.5 pr-2">
                      <input
                        type="checkbox"
                        aria-label={b.name}
                        checked={selectedSlugs.includes(b.slug)}
                        onChange={() => toggleSelect(b.slug)}
                      />
                    </td>
                    <td className="py-2.5 pr-3">
                      <a
                        href={b.website}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="font-semibold hover:text-[var(--primary)] hover:underline"
                      >
                        {b.name}
                      </a>
                      <div className="text-[11px] text-[var(--muted-foreground)]">
                        {b.headquarters_country}
                      </div>
                    </td>
                    <td className="px-2">
                      <div className="flex flex-wrap gap-1">
                        {(b.regulators as string[]).map((reg) => (
                          <Badge key={reg} variant="outline">
                            {reg}
                          </Badge>
                        ))}
                      </div>
                    </td>
                    <td className="px-2 text-right font-mono-num">
                      {formatCurrency(b.min_deposit, b.min_deposit_currency, locale)}
                    </td>
                    <td className="px-2 text-right font-mono-num">{b.stock_commission_text}</td>
                    <td className="pl-2 text-right font-mono-num">
                      {formatDecimal(b.fx_fee_percent, locale, 2)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardContent>
      </Card>

      {comparison && (
        <Card>
          <CardHeader>
            <CardTitle>{dict.brokers.comparisonTitle}</CardTitle>
          </CardHeader>
          <CardContent className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-[var(--border)] text-[11px] text-[var(--muted-foreground)]">
                  <th className="py-2 pr-3 font-medium">{dict.brokers.colBroker}</th>
                  {comparison.brokers.map((b) => (
                    <th key={b.id} className="py-2 px-3 font-semibold text-[var(--foreground)]">
                      {b.name}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border)]">
                <tr>
                  <td className="py-2 pr-3 text-[var(--muted-foreground)]">
                    {dict.brokers.colMinDeposit}
                  </td>
                  {comparison.brokers.map((b) => (
                    <td key={b.id} className="py-2 px-3 font-mono-num">
                      {formatCurrency(b.min_deposit, b.min_deposit_currency, locale)}{" "}
                      {comparison.lowest_min_deposit_slug === b.slug && (
                        <Badge variant="bullish">{dict.brokers.lowestBadge}</Badge>
                      )}
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2 pr-3 text-[var(--muted-foreground)]">
                    {dict.brokers.colFxFee}
                  </td>
                  {comparison.brokers.map((b) => (
                    <td key={b.id} className="py-2 px-3 font-mono-num">
                      {formatDecimal(b.fx_fee_percent, locale, 2)}%{" "}
                      {comparison.lowest_fx_fee_slug === b.slug && (
                        <Badge variant="bullish">{dict.brokers.lowestBadge}</Badge>
                      )}
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2 pr-3 text-[var(--muted-foreground)]">
                    {dict.brokers.colCommission}
                  </td>
                  {comparison.brokers.map((b) => (
                    <td key={b.id} className="py-2 px-3 font-mono-num">
                      {b.stock_commission_text}
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2 pr-3 text-[var(--muted-foreground)]">
                    {dict.brokers.colFractional}
                  </td>
                  {comparison.brokers.map((b) => (
                    <td key={b.id} className="py-2 px-3">
                      {b.has_fractional_shares ? dict.brokers.yes : dict.brokers.no}
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2 pr-3 text-[var(--muted-foreground)]">
                    {dict.brokers.colDemo}
                  </td>
                  {comparison.brokers.map((b) => (
                    <td key={b.id} className="py-2 px-3">
                      {b.has_demo_account ? dict.brokers.yes : dict.brokers.no}
                    </td>
                  ))}
                </tr>
              </tbody>
            </table>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
