import type { Metadata } from "next";
import Link from "next/link";
import { ArrowDownRight, ArrowLeft, ArrowUpRight } from "lucide-react";
import { InstrumentChart } from "@/components/charts/instrument-chart";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";
import { formatCurrency, formatDecimal } from "@/lib/formatters";
import { getInstrumentDetail, getInstrumentHistory } from "@/services/markets";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}): Promise<Metadata> {
  const { locale: rawLocale, slug } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);
  const instrument = await getInstrumentDetail(slug);

  const title = instrument
    ? `${instrument.name} (${instrument.currency}) | ${dict.brand.name}`
    : `${dict.instrument.notFoundTitle} | ${dict.brand.name}`;
  const description =
    instrument?.description ||
    `${dict.instrument.answerPrefix} ${instrument?.name ?? slug} — ${dict.brand.tagline}`;

  return {
    title,
    description,
    alternates: {
      canonical: `/${locale}/instruments/${slug}`,
      languages: {
        es: `/es/instruments/${slug}`,
        en: `/en/instruments/${slug}`,
        "x-default": `/es/instruments/${slug}`,
      },
    },
  };
}

export default async function InstrumentDetailPage({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}) {
  const { locale: rawLocale, slug } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  const [instrument, history] = await Promise.all([
    getInstrumentDetail(slug),
    getInstrumentHistory(slug, "1d", "1M"),
  ]);

  if (!instrument) {
    return (
      <Card className="max-w-lg">
        <CardHeader>
          <CardTitle>{dict.instrument.notFoundTitle}</CardTitle>
          <CardDescription>{dict.instrument.notFoundBody}</CardDescription>
        </CardHeader>
        <CardContent>
          <Button asChild variant="outline">
            <Link href={`/${locale}/markets`}>
              <ArrowLeft className="h-4 w-4" />
              {dict.instrument.backToMarkets}
            </Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  const quote = instrument.latest_quote;
  const currency = instrument.currency ?? "USD";
  const ticker =
    instrument.identifiers.find((i) => i.identifier_type === "TICKER")?.identifier_value ??
    instrument.slug.toUpperCase();
  const pct = quote?.change_percent ? Number(quote.change_percent) : null;
  const bullish = pct !== null ? pct >= 0 : null;

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "FinancialProduct",
    name: instrument.name,
    alternateName: ticker,
    description: instrument.description || undefined,
    category: instrument.instrument_type,
    offers: quote
      ? {
          "@type": "Offer",
          price: quote.price,
          priceCurrency: quote.currency,
          availability: "https://schema.org/InStock",
        }
      : undefined,
  };

  return (
    <article className="space-y-6">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />

      <div className="flex items-center justify-between gap-2">
        <Button asChild variant="ghost" size="sm" className="-ml-2 h-8 text-xs">
          <Link href={`/${locale}/markets`}>
            <ArrowLeft className="h-3.5 w-3.5" />
            {dict.instrument.backToMarkets}
          </Link>
        </Button>

        {quote && (
          <Badge variant={quote.data_status === "STALE" ? "warning" : "secondary"}>
            {quote.data_status} · {quote.provider_name}
          </Badge>
        )}
      </div>

      {/* Answer-First GEO Header Block */}
      <header className="rounded-[8px] border border-[var(--border)] bg-[var(--surface)] p-5 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="font-mono-num text-sm font-bold text-[var(--primary)]">
                {ticker}
              </span>
              <Badge variant="outline">{instrument.instrument_type}</Badge>
              {instrument.country_code && (
                <Badge variant="secondary">{instrument.country_code}</Badge>
              )}
            </div>
            <h1 className="text-2xl font-bold tracking-tight">{instrument.name}</h1>
            {instrument.description && (
              <p className="text-sm text-[var(--muted-foreground)] max-w-3xl">
                {instrument.description}
              </p>
            )}
          </div>

          <div className="text-left sm:text-right">
            {quote ? (
              <>
                <div className="text-3xl font-bold font-mono-num tracking-tight">
                  {formatCurrency(quote.price, quote.currency, locale)}
                </div>
                {pct !== null && (
                  <div className="mt-1 inline-flex items-center gap-1">
                    <Badge variant={bullish ? "bullish" : "bearish"}>
                      {bullish ? (
                        <ArrowUpRight className="h-3.5 w-3.5" />
                      ) : (
                        <ArrowDownRight className="h-3.5 w-3.5" />
                      )}
                      {bullish ? "+" : ""}
                      {pct.toFixed(2)}%
                    </Badge>
                  </div>
                )}
              </>
            ) : (
              <p className="text-sm text-[var(--muted-foreground)]">{dict.instrument.noQuote}</p>
            )}
          </div>
        </div>

        {/* GEO Provenance & Freshness line rendered in SSR */}
        <div className="flex flex-wrap items-center gap-x-4 gap-y-1 border-t border-[var(--border)] pt-3 text-xs text-[var(--muted-foreground)]">
          <span>
            {dict.instrument.answerPrefix}{" "}
            <strong className="font-mono-num text-[var(--foreground)]">
              {quote ? `${quote.price} ${quote.currency}` : dict.home.notAvailable}
            </strong>
          </span>
          {quote && (
            <>
              <span className="font-mono-num">
                {dict.instrument.updatedLabel}:{" "}
                {quote.market_timestamp.replace("T", " ").slice(0, 16)} UTC
              </span>
              <span>
                {dict.instrument.sourceLabel}:{" "}
                {quote.attribution_text || quote.provider_name}
              </span>
            </>
          )}
        </div>
      </header>

      {/* Dual-Density Interactive Apache ECharts */}
      <Card>
        <CardHeader>
          <CardTitle>{dict.instrument.chartTitle}</CardTitle>
        </CardHeader>
        <CardContent>
          <InstrumentChart
            slug={instrument.slug}
            currency={currency}
            locale={locale}
            dict={dict}
            initialHistory={history}
          />
        </CardContent>
      </Card>

      {/* Core KPI Grid + Global Identifiers Table */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <Card>
          <CardHeader>
            <CardTitle>{dict.instrument.status}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-[var(--muted-foreground)]">{dict.instrument.currency}</span>
              <span className="font-mono-num font-medium">{instrument.currency}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-[var(--muted-foreground)]">{dict.instrument.country}</span>
              <span className="font-mono-num font-medium">{instrument.country_code || "—"}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-[var(--muted-foreground)]">{dict.instrument.volume}</span>
              <span className="font-mono-num font-medium">
                {quote?.volume ? formatDecimal(quote.volume, locale, 0) : "—"}
              </span>
            </div>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>{dict.instrument.identifiersTitle}</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[var(--border)] text-[var(--muted-foreground)]">
                    <th className="py-1.5 text-left">{dict.instrument.identifierType}</th>
                    <th className="py-1.5 text-left">{dict.instrument.identifierValue}</th>
                    <th className="py-1.5 text-right">{dict.instrument.identifierExchange}</th>
                    <th className="py-1.5 text-right">{dict.instrument.identifierProvider}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border)]">
                  {instrument.identifiers.map((ident) => (
                    <tr key={ident.id}>
                      <td className="py-2 font-medium">{ident.identifier_type}</td>
                      <td className="py-2 font-mono-num font-semibold">
                        {ident.identifier_value}
                      </td>
                      <td className="py-2 text-right font-mono-num text-[var(--muted-foreground)]">
                        {ident.exchange_mic ?? "—"}
                      </td>
                      <td className="py-2 text-right text-[var(--muted-foreground)]">
                        {ident.provider_code ?? "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>
    </article>
  );
}
