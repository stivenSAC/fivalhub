import type { Metadata } from "next";
import { Badge } from "@/components/ui/badge";
import { CalculatorsWorkspace } from "@/features/finance/calculators-workspace";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";
import type { CalculatorTypeEnum } from "@/services/calculators";

const VALID_TABS = new Set<CalculatorTypeEnum>([
  "compound-interest",
  "loan",
  "investment-return",
  "inflation",
  "dividend",
  "dca",
  "mortgage",
  "retirement",
  "savings-goal",
  "emergency-fund",
  "currency-conversion",
  "break-even",
  "position-size",
  "real-return",
]);

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return {
    title: `${dict.calculators.title} | ${dict.brand.name}`,
    description: dict.calculators.subtitle,
    alternates: {
      canonical: `/${locale}/calculators`,
      languages: {
        es: "/es/calculators",
        en: "/en/calculators",
        "x-default": "/es/calculators",
      },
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
  const rawTab = resolvedSearch.tab as CalculatorTypeEnum | undefined;
  const initialTab = rawTab && VALID_TABS.has(rawTab) ? rawTab : "compound-interest";

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    name: `${dict.brand.name} — ${dict.calculators.title}`,
    applicationCategory: "FinanceApplication",
    operatingSystem: "Web",
    offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
  };

  return (
    <section className="space-y-5">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[var(--border)] pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">{dict.calculators.title}</h1>
          <p className="text-sm text-[var(--muted-foreground)]">{dict.calculators.subtitle}</p>
        </div>
        <Badge variant="default">{dict.calculators.badge}</Badge>
      </div>

      <CalculatorsWorkspace locale={locale} dict={dict} initialTab={initialTab} />
    </section>
  );
}
