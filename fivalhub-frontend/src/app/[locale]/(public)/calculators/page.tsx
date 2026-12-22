import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { Badge } from "@/components/ui/badge";
import { CalculatorsHub } from "@/features/calculators/calculators-hub";
import { ALL_CALCULATORS, CALCULATORS_BY_SLUG } from "@/features/calculators/catalog";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://fivalhub.io";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  const title =
    locale === "es"
      ? `35 Calculadoras Financieras Online Gratis | ${dict.brand.name}`
      : `35 Free Online Financial Calculators | ${dict.brand.name}`;
  const description =
    locale === "es"
      ? "Directorio completo de 35 calculadoras financieras exactas: interés compuesto, CDT, hipotecas, préstamos, tasas EA/APR, FIRE, IVA, salario, cripto y trading."
      : "Complete directory of 35 deterministic financial calculators: compound interest, CDs, mortgages, loans, EAR/APR, FIRE, VAT, salary, crypto, and trading.";

  return {
    title,
    description,
    alternates: {
      canonical: `/${locale}/calculators`,
      languages: {
        es: "/es/calculators",
        en: "/en/calculators",
        "x-default": "/es/calculators",
      },
    },
    openGraph: {
      title,
      description,
      type: "website",
      url: `${SITE_URL}/${locale}/calculators`,
      images: ["/opengraph-image"],
    },
  };
}

export default async function CalculatorsPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<{ tab?: string }>;
}) {
  const [{ locale: rawLocale }, resolvedSearch] = await Promise.all([params, searchParams]);
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  // Seamless backwards compatibility for legacy /calculators?tab=<slug> links
  if (resolvedSearch.tab && CALCULATORS_BY_SLUG[resolvedSearch.tab]) {
    redirect(`/${locale}/calculators/${resolvedSearch.tab}`);
  }

  const collectionJsonLd = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: `${dict.brand.name} — ${dict.calculators.title}`,
    description: dict.calculators.subtitle,
    url: `${SITE_URL}/${locale}/calculators`,
    inLanguage: locale,
    mainEntity: {
      "@type": "ItemList",
      numberOfItems: ALL_CALCULATORS.length,
      itemListElement: ALL_CALCULATORS.map((calc, index) => ({
        "@type": "ListItem",
        position: index + 1,
        name: calc.title[locale],
        url: `${SITE_URL}/${locale}/calculators/${calc.slug}`,
      })),
    },
  };

  return (
    <section className="space-y-6">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(collectionJsonLd) }}
      />
      <header className="flex flex-wrap items-start justify-between gap-3 border-b border-[var(--border)] pb-4">
        <div className="space-y-1">
          <h1 className="text-2xl font-bold tracking-tight">{dict.calculators.title}</h1>
          <p className="text-sm text-[var(--muted-foreground)] max-w-3xl">
            {dict.calculators.subtitle}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="secondary" className="font-mono-num">
            {ALL_CALCULATORS.length} {dict.calculators.hubCountSuffix}
          </Badge>
          <Badge variant="default">{dict.calculators.badge}</Badge>
        </div>
      </header>

      <CalculatorsHub locale={locale} dict={dict} />
    </section>
  );
}
