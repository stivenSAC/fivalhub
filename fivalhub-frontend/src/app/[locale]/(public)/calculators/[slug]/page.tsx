import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight, BookOpen, Calculator, ChevronRight, HelpCircle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { CalculatorRunner } from "@/features/calculators/calculator-runner";
import {
  CALCULATOR_CATEGORIES,
  CALCULATOR_SLUGS,
  getCalculatorBySlug,
  getRelatedCalculators,
} from "@/features/calculators/catalog";
import { DEFAULT_LOCALE, getDictionary, isValidLocale, LOCALES } from "@/i18n/config";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://fivalhub.io";

export function generateStaticParams() {
  return LOCALES.flatMap((locale) =>
    CALCULATOR_SLUGS.map((slug) => ({
      locale,
      slug,
    })),
  );
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}): Promise<Metadata> {
  const { locale: rawLocale, slug } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);
  const calc = getCalculatorBySlug(slug);

  if (!calc) {
    return {
      title: `${dict.calculators.title} | ${dict.brand.name}`,
    };
  }

  const title = `${calc.seoTitle[locale]} | ${dict.brand.name}`;
  const description = calc.seoDescription[locale];

  return {
    title,
    description,
    alternates: {
      canonical: `/${locale}/calculators/${calc.slug}`,
      languages: {
        es: `/es/calculators/${calc.slug}`,
        en: `/en/calculators/${calc.slug}`,
        "x-default": `/es/calculators/${calc.slug}`,
      },
    },
    openGraph: {
      title,
      description,
      type: "website",
      url: `${SITE_URL}/${locale}/calculators/${calc.slug}`,
      images: ["/opengraph-image"],
    },
  };
}

export default async function CalculatorDetailPage({
  params,
}: {
  params: Promise<{ locale: string; slug: string }>;
}) {
  const { locale: rawLocale, slug } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);
  const calc = getCalculatorBySlug(slug);

  if (!calc) {
    notFound();
  }

  const categoryDef = CALCULATOR_CATEGORIES.find((cat) => cat.id === calc.category);
  const related = getRelatedCalculators(calc);
  const pageUrl = `${SITE_URL}/${locale}/calculators/${calc.slug}`;

  const softwareJsonLd = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    name: calc.title[locale],
    description: calc.seoDescription[locale],
    url: pageUrl,
    inLanguage: locale,
    applicationCategory: "FinanceApplication",
    operatingSystem: "Web",
    isAccessibleForFree: true,
    offers: {
      "@type": "Offer",
      price: "0",
      priceCurrency: "USD",
    },
    publisher: {
      "@type": "Organization",
      name: dict.brand.name,
      url: SITE_URL,
    },
  };

  const faqJsonLd = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: calc.faqs.map((faq) => ({
      "@type": "Question",
      name: faq.question[locale],
      acceptedAnswer: {
        "@type": "Answer",
        text: faq.answer[locale],
      },
    })),
  };

  const breadcrumbJsonLd = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: [
      {
        "@type": "ListItem",
        position: 1,
        name: dict.calculators.breadcrumbHome,
        item: `${SITE_URL}/${locale}`,
      },
      {
        "@type": "ListItem",
        position: 2,
        name: dict.calculators.breadcrumbCalculators,
        item: `${SITE_URL}/${locale}/calculators`,
      },
      {
        "@type": "ListItem",
        position: 3,
        name: calc.title[locale],
        item: pageUrl,
      },
    ],
  };

  return (
    <article className="space-y-8">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(softwareJsonLd) }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(faqJsonLd) }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbJsonLd) }}
      />

      {/* Breadcrumb + Back Link */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <nav
          aria-label="Breadcrumb"
          className="flex flex-wrap items-center gap-1.5 text-xs text-[var(--muted-foreground)]"
        >
          <Link href={`/${locale}`} className="hover:text-[var(--foreground)] transition-colors">
            {dict.calculators.breadcrumbHome}
          </Link>
          <ChevronRight className="h-3.5 w-3.5" />
          <Link
            href={`/${locale}/calculators`}
            className="hover:text-[var(--foreground)] transition-colors"
          >
            {dict.calculators.breadcrumbCalculators}
          </Link>
          <ChevronRight className="h-3.5 w-3.5" />
          <span className="font-medium text-[var(--foreground)]">{calc.title[locale]}</span>
        </nav>

        <Button asChild variant="ghost" size="sm" className="h-8 text-xs">
          <Link href={`/${locale}/calculators`}>
            <ArrowLeft className="h-3.5 w-3.5" />
            {dict.calculators.backToHub}
          </Link>
        </Button>
      </div>

      {/* Answer-First GEO Header */}
      <header className="rounded-[8px] border border-[var(--border)] bg-[var(--surface)] p-5 space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          {categoryDef && <Badge variant="outline">{categoryDef.label[locale]}</Badge>}
          <Badge variant="secondary">{dict.calculators.badge}</Badge>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">{calc.title[locale]}</h1>
        <p className="text-sm leading-relaxed text-[var(--muted-foreground)] max-w-3xl">
          {calc.answerSummary[locale]}
        </p>
      </header>

      {/* Interactive Deterministic Calculator */}
      <CalculatorRunner calc={calc} locale={locale} dict={dict} autoCalculate />

      {/* Formula & Worked Example (SSR for SEO / GEO) */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <Card>
          <CardHeader className="flex flex-row items-center gap-2 pb-2">
            <BookOpen className="h-4 w-4 text-[var(--primary)]" />
            <CardTitle className="text-base">{dict.calculators.formulaTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="rounded-[6px] border border-[var(--border)] bg-[var(--background)] px-3.5 py-2.5 font-mono-num text-xs sm:text-sm font-medium text-[var(--foreground)] overflow-x-auto">
              {calc.formula}
            </div>
            <p className="text-xs leading-relaxed text-[var(--muted-foreground)]">
              {calc.formulaNote[locale]}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center gap-2 pb-2">
            <Calculator className="h-4 w-4 text-[var(--primary)]" />
            <CardTitle className="text-base">{dict.calculators.exampleTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <p className="text-sm leading-relaxed text-[var(--foreground)]">
              {calc.exampleText[locale]}
            </p>
            <p className="text-xs text-[var(--muted-foreground)]">{calc.shortDescription[locale]}</p>
          </CardContent>
        </Card>
      </section>

      {/* Bilingual FAQ Section (Matches FAQPage JSON-LD 1:1) */}
      <section aria-labelledby="calc-faq-heading" className="space-y-4">
        <div className="flex items-center gap-2">
          <HelpCircle className="h-4 w-4 text-[var(--primary)]" />
          <h2 id="calc-faq-heading" className="text-lg font-semibold tracking-tight">
            {dict.calculators.faqTitle}
          </h2>
        </div>

        <div className="rounded-[8px] border border-[var(--border)] bg-[var(--surface)] divide-y divide-[var(--border)]">
          {calc.faqs.map((faq, idx) => (
            <div key={idx} className="p-4 space-y-1.5">
              <h3 className="text-sm font-semibold text-[var(--foreground)]">
                {faq.question[locale]}
              </h3>
              <p className="text-xs sm:text-sm leading-relaxed text-[var(--muted-foreground)]">
                {faq.answer[locale]}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Internal Linking — Related Calculators */}
      {related.length > 0 && (
        <section aria-labelledby="calc-related-heading" className="space-y-3">
          <h2 id="calc-related-heading" className="text-lg font-semibold tracking-tight">
            {dict.calculators.relatedTitle}
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {related.map((rel) => (
              <Link
                key={rel.slug}
                href={`/${locale}/calculators/${rel.slug}`}
                className="group flex flex-col justify-between rounded-[8px] border border-[var(--border)] bg-[var(--surface)] p-3.5 transition-colors hover:border-[var(--primary)]"
              >
                <div className="space-y-1">
                  <h3 className="text-xs font-semibold text-[var(--foreground)] group-hover:text-[var(--primary)] transition-colors">
                    {rel.title[locale]}
                  </h3>
                  <p className="text-[11px] leading-relaxed text-[var(--muted-foreground)] line-clamp-2">
                    {rel.shortDescription[locale]}
                  </p>
                </div>
                <span className="mt-3 inline-flex items-center gap-1 text-[11px] font-medium text-[var(--primary)]">
                  {dict.calculators.hubOpenCalculator}
                  <ArrowRight className="h-3 w-3 transition-transform group-hover:translate-x-0.5" />
                </span>
              </Link>
            ))}
          </div>
        </section>
      )}
    </article>
  );
}
