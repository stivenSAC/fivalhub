import type { Metadata } from "next";
import { EconomyWorkspace } from "@/features/economy/economy-workspace";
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
    title: `${dict.economy.title} | ${dict.brand.name}`,
    description: dict.economy.subtitle,
    alternates: {
      canonical: `/${locale}/economy`,
      languages: {
        es: "/es/economy",
        en: "/en/economy",
        "x-default": "/es/economy",
      },
    },
  };
}

export default async function EconomyPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Dataset",
    name: dict.economy.title,
    description: dict.economy.subtitle,
    inLanguage: locale,
    creator: {
      "@type": "Organization",
      name: dict.brand.name,
    },
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <EconomyWorkspace locale={locale} dict={dict} />
    </>
  );
}
