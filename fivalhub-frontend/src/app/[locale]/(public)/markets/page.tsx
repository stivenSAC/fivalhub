import type { Metadata } from "next";
import { TickerBar } from "@/components/financial/ticker-bar";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MarketsHub } from "@/features/markets/markets-hub";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";
import { formatDecimal } from "@/lib/formatters";
import { getExchanges, getMarketsOverview, searchInstruments } from "@/services/markets";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://fivalhub.io";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return {
    title: `${dict.markets.title} | ${dict.brand.name}`,
    description: dict.markets.subtitle,
    alternates: {
      canonical: `/${locale}/markets`,
      languages: {
        es: "/es/markets",
        en: "/en/markets",
        "x-default": "/es/markets",
      },
    },
  };
}

export default async function MarketsPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  const [overview, instrumentsPage, exchanges] = await Promise.all([
    getMarketsOverview(),
    searchInstruments(),
    getExchanges(),
  ]);

  const marketsJsonLd = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: `${dict.brand.name} — ${dict.markets.title}`,
    description: dict.markets.subtitle,
    url: `${SITE_URL}/${locale}/markets`,
    inLanguage: locale,
    numberOfItems: instrumentsPage.count,
  };

  return (
    <section className="space-y-5">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(marketsJsonLd) }}
      />
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[var(--border)] pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">{dict.markets.title}</h1>
          <p className="text-sm text-[var(--muted-foreground)]">{dict.markets.subtitle}</p>
        </div>
        <Badge variant="default">{dict.markets.statusBadge}</Badge>
      </div>

      {overview && (
        <TickerBar
          locale={locale}
          instruments={overview.featured_instruments}
          fxRates={overview.fx_rates}
        />
      )}

      <MarketsHub
        locale={locale}
        dict={dict}
        initialInstruments={instrumentsPage.results}
        exchanges={exchanges}
      />

      {overview && (overview.fx_rates.length > 0 || overview.markets.length > 0) && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {overview.fx_rates.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>{dict.markets.fxTitle}</CardTitle>
              </CardHeader>
              <CardContent>
                <table className="w-full border-collapse text-xs">
                  <thead>
                    <tr className="border-b border-[var(--border)] text-[var(--muted-foreground)]">
                      <th className="py-1.5 text-left">Pair</th>
                      <th className="py-1.5 text-right">Rate</th>
                      <th className="py-1.5 text-right">Source</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[var(--border)]">
                    {overview.fx_rates.map((fx) => (
                      <tr key={fx.id}>
                        <td className="py-1.5 font-mono-num font-semibold">
                          {fx.base_currency}/{fx.quote_currency}
                        </td>
                        <td className="py-1.5 text-right font-mono-num">
                          {formatDecimal(fx.rate, locale, 4)}
                        </td>
                        <td className="py-1.5 text-right text-[var(--muted-foreground)]">
                          {fx.provider_code}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </CardContent>
            </Card>
          )}

          {overview.markets.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>{dict.markets.marketsCoverageTitle}</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {overview.markets.map((m) => (
                    <div
                      key={m.id}
                      className="flex items-center justify-between rounded-[6px] border border-[var(--border)] px-3 py-2 text-xs"
                    >
                      <div>
                        <p className="font-semibold">{m.name}</p>
                        <p className="text-[var(--muted-foreground)] font-mono-num">
                          {m.code} · {m.timezone}
                        </p>
                      </div>
                      <Badge variant="outline">{m.currency}</Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </section>
  );
}
