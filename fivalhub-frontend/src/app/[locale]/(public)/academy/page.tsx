import type { Metadata } from "next";
import { AcademyWorkspace } from "@/features/academy/academy-workspace";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return {
    title: `${dict.academy.title} | ${dict.brand.name}`,
    description: dict.academy.subtitle,
    alternates: {
      canonical: `/${locale}/academy`,
      languages: {
        es: "/es/academy",
        en: "/en/academy",
        "x-default": "/es/academy",
      },
    },
  };
}

export default async function AcademyPage({
  params,
  searchParams,
}: {
  params: Promise<{ locale: string }>;
  searchParams: Promise<{ term?: string }>;
}) {
  const { locale: rawLocale } = await params;
  const { term } = await searchParams;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "DefinedTermSet",
    name: dict.academy.title,
    description: dict.academy.subtitle,
    inLanguage: locale,
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <AcademyWorkspace locale={locale} dict={dict} initialTermSlug={term} />
    </>
  );
}
