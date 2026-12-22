import type { Metadata } from "next";
import { ComparatorWorkspace } from "@/features/instruments/comparator-workspace";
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

  return {
    title: `${dict.compare.title} | ${dict.brand.name}`,
    description: dict.compare.subtitle,
    alternates: {
      canonical: `/${locale}/compare`,
      languages: {
        es: "/es/compare",
        en: "/en/compare",
        "x-default": "/es/compare",
      },
    },
  };
}

export default async function ComparePage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  const compareJsonLd = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    name: `${dict.brand.name} — ${dict.compare.title}`,
    description: dict.compare.subtitle,
    url: `${SITE_URL}/${locale}/compare`,
    inLanguage: locale,
    applicationCategory: "FinanceApplication",
    operatingSystem: "Web",
    isAccessibleForFree: true,
    offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
  };

  return (
    <section className="space-y-5">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(compareJsonLd) }}
      />
      <div className="border-b border-[var(--border)] pb-4">
        <h1 className="text-2xl font-bold tracking-tight">{dict.compare.title}</h1>
        <p className="text-sm text-[var(--muted-foreground)]">{dict.compare.subtitle}</p>
      </div>

      <ComparatorWorkspace locale={locale} dict={dict} />
    </section>
  );
}
