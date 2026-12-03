import type { Metadata } from "next";
import { NewsWorkspace } from "@/features/news/news-workspace";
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
    title: `${dict.news.title} | ${dict.brand.name}`,
    description: dict.news.subtitle,
    alternates: {
      canonical: `/${locale}/news`,
      languages: {
        es: "/es/news",
        en: "/en/news",
        "x-default": "/es/news",
      },
    },
  };
}

export default async function NewsPage({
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
    name: dict.news.title,
    description: dict.news.subtitle,
    inLanguage: locale,
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <NewsWorkspace locale={locale} dict={dict} />
    </>
  );
}
