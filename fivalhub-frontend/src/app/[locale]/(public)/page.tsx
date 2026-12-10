import type { Metadata } from "next";
import Link from "next/link";
import {
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  Bell,
  Briefcase,
  Building2,
  Calculator,
  CalendarDays,
  GitCompareArrows,
  Globe,
  GraduationCap,
  LayoutDashboard,
  Newspaper,
  Wallet,
} from "lucide-react";
import { TickerBar } from "@/components/financial/ticker-bar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";
import { formatCurrency } from "@/lib/formatters";
import { getMarketsOverview } from "@/services/markets";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return {
    title: `${dict.brand.name} — ${dict.brand.tagline}`,
    description: dict.home.subtitle,
    alternates: {
      canonical: `/${locale}`,
      languages: {
        es: "/es",
        en: "/en",
        "x-default": "/es",
      },
    },
  };
}

export default async function HomePage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);
  const overview = await getMarketsOverview();

  const websiteJsonLd = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    name: dict.brand.name,
    url: `${SITE_URL}/${locale}`,
    inLanguage: locale,
    potentialAction: {
      "@type": "SearchAction",
      target: `${SITE_URL}/${locale}/markets?search={search_term_string}`,
      "query-input": "required name=search_term_string",
    },
  };

  const areaPillars = [
    {
      title: dict.nav.sections.markets,
      items: [
        {
          href: `/${locale}/markets`,
          label: dict.nav.markets,
          description: dict.nav.descriptions.markets,
          icon: BarChart3,
        },
        {
          href: `/${locale}/compare`,
          label: dict.nav.compare,
          description: dict.nav.descriptions.compare,
          icon: GitCompareArrows,
        },
        {
          href: `/${locale}/calendar`,
          label: dict.nav.calendar,
          description: dict.nav.descriptions.calendar,
          icon: CalendarDays,
        },
      ],
    },
    {
      title: dict.nav.sections.tools,
      items: [
        {
          href: `/${locale}/calculators`,
          label: dict.nav.calculators,
          description: dict.nav.descriptions.calculators,
          icon: Calculator,
        },
        {
          href: `/${locale}/brokers`,
          label: dict.nav.brokers,
          description: dict.nav.descriptions.brokers,
          icon: Building2,
        },
      ],
    },
    {
      title: dict.nav.sections.insights,
      items: [
        {
          href: `/${locale}/economy`,
          label: dict.nav.economy,
          description: dict.nav.descriptions.economy,
          icon: Globe,
        },
        {
          href: `/${locale}/news`,
          label: dict.nav.news,
          description: dict.nav.descriptions.news,
          icon: Newspaper,
        },
        {
          href: `/${locale}/academy`,
          label: dict.nav.academy,
          description: dict.nav.descriptions.academy,
          icon: GraduationCap,
        },
      ],
    },
    {
      title: dict.nav.sections.mySpace,
      items: [
        {
          href: `/${locale}/dashboard`,
          label: dict.nav.dashboard,
          description: dict.nav.descriptions.dashboard,
          icon: LayoutDashboard,
        },
        {
          href: `/${locale}/portfolios`,
          label: dict.nav.portfolios,
          description: dict.nav.descriptions.portfolios,
          icon: Briefcase,
        },
        {
          href: `/${locale}/finance`,
          label: dict.nav.finance,
          description: dict.nav.descriptions.finance,
          icon: Wallet,
        },
        {
          href: `/${locale}/alerts`,
          label: dict.nav.alerts,
          description: dict.nav.descriptions.alerts,
          icon: Bell,
        },
      ],
    },
  ];

  const featuredInstruments = overview?.featured_instruments ?? [];

  return (
    <section className="space-y-6">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(websiteJsonLd) }}
      />

      {/* Editorial Value Proposition Header */}
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[var(--border)] pb-5">
        <div className="space-y-1.5 max-w-2xl">
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[var(--foreground)]">
            {dict.home.title}
          </h1>
          <p className="text-sm text-[var(--muted-foreground)] leading-relaxed">
            {dict.home.subtitle}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button asChild>
            <Link href={`/${locale}/markets`}>
              {dict.home.viewAllMarkets}
              <ArrowRight className="h-4 w-4" />
            </Link>
          </Button>
          <Button asChild variant="outline">
            <Link href={`/${locale}/calculators`}>{dict.home.openCalculators}</Link>
          </Button>
          <Button asChild variant="secondary">
            <Link href={`/${locale}/compare`}>{dict.home.compareAssets}</Link>
          </Button>
        </div>
      </div>

      {/* Live Ticker Bar (Instruments + Clickable FX) */}
      {overview && (
        <TickerBar
          locale={locale}
          instruments={overview.featured_instruments}
          fxRates={overview.fx_rates}
        />
      )}

      {/* Live Market & Currencies Snapshot */}
      {featuredInstruments.length > 0 && (
        <Card>
          <CardHeader className="flex flex-row flex-wrap items-center justify-between gap-3">
            <div>
              <CardTitle>{dict.home.liveMarketsTitle}</CardTitle>
              <CardDescription>{dict.home.liveMarketsSubtitle}</CardDescription>
            </div>
            <Button asChild variant="ghost" size="sm" className="text-xs">
              <Link href={`/${locale}/markets`}>
                {dict.home.viewAllMarkets}
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            </Button>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full border-collapse">
                <thead>
                  <tr className="border-b border-[var(--border)] text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                    <th className="py-2 pr-4 text-left">{dict.markets.colInstrument}</th>
                    <th className="py-2 px-3 text-left">{dict.markets.colType}</th>
                    <th className="py-2 px-3 text-right">{dict.home.kpiPrice}</th>
                    <th className="py-2 px-3 text-right">{dict.home.kpiChange}</th>
                    <th className="py-2 pl-3 text-right">{dict.markets.colAction}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border)] text-sm">
                  {featuredInstruments.slice(0, 8).map((item) => {
                    const quote = item.latest_quote;
                    const pct = quote?.change_percent ? Number(quote.change_percent) : null;
                    const bullish = pct !== null ? pct >= 0 : null;
                    return (
                      <tr
                        key={item.id}
                        className="hover:bg-[var(--surface-muted)]/60 transition-colors"
                      >
                        <td className="py-2.5 pr-4 text-left">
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
                        <td className="py-2.5 px-3 text-left">
                          <Badge variant="outline">{item.instrument_type}</Badge>
                        </td>
                        <td className="py-2.5 px-3 text-right font-mono-num font-medium">
                          {quote ? formatCurrency(quote.price, quote.currency, locale) : "—"}
                        </td>
                        <td className="py-2.5 px-3 text-right">
                          {pct !== null ? (
                            <Badge variant={bullish ? "bullish" : "bearish"}>
                              {bullish ? (
                                <ArrowUpRight className="h-3 w-3" />
                              ) : (
                                <ArrowDownRight className="h-3 w-3" />
                              )}
                              {bullish ? "+" : ""}
                              {pct.toFixed(2)}%
                            </Badge>
                          ) : (
                            <span className="text-xs text-[var(--muted-foreground)]">—</span>
                          )}
                        </td>
                        <td className="py-2.5 pl-3 text-right">
                          <Button asChild variant="ghost" size="sm" className="h-7 text-xs">
                            <Link href={`/${locale}/instruments/${item.slug}`}>
                              {dict.markets.viewDetail}
                            </Link>
                          </Button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* 4-Area Connected Feature Map */}
      <div className="space-y-3">
        <div>
          <h2 className="text-lg font-bold tracking-tight">{dict.home.quickActionsTitle}</h2>
          <p className="text-sm text-[var(--muted-foreground)]">{dict.home.quickActionsSubtitle}</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {areaPillars.map((pillar) => (
            <Card key={pillar.title}>
              <CardHeader className="pb-3">
                <CardTitle className="text-base">{pillar.title}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-1.5">
                {pillar.items.map((item) => {
                  const Icon = item.icon;
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className="flex items-start gap-3 rounded-[6px] p-2.5 hover:bg-[var(--surface-muted)]/70 transition-colors"
                    >
                      <span className="mt-0.5 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-[6px] border border-[var(--border)] bg-[var(--background)] text-[var(--primary)]">
                        <Icon className="h-4 w-4" />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block text-sm font-semibold text-[var(--foreground)]">
                          {item.label}
                        </span>
                        <span className="mt-0.5 block text-xs text-[var(--muted-foreground)] leading-snug">
                          {item.description}
                        </span>
                      </span>
                      <ArrowRight className="h-4 w-4 text-[var(--muted-foreground)] mt-1 shrink-0" />
                    </Link>
                  );
                })}
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
}
