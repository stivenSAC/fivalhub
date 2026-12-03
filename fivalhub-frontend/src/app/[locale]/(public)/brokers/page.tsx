import type { Metadata } from "next";
import { BrokersWorkspace } from "@/features/brokers/brokers-workspace";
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
    title: `${dict.brokers.title} | ${dict.brand.name}`,
    description: dict.brokers.subtitle,
    alternates: {
      canonical: `/${locale}/brokers`,
      languages: {
        es: "/es/brokers",
        en: "/en/brokers",
        "x-default": "/es/brokers",
      },
    },
  };
}

export default async function BrokersPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: dict.brokers.title,
    description: dict.brokers.subtitle,
    inLanguage: locale,
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <BrokersWorkspace locale={locale} dict={dict} />
    </>
  );
}
