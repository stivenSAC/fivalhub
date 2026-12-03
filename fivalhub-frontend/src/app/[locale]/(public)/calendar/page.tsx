import type { Metadata } from "next";
import { CalendarWorkspace } from "@/features/calendar/calendar-workspace";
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
    title: `${dict.calendar.title} | ${dict.brand.name}`,
    description: dict.calendar.subtitle,
    alternates: {
      canonical: `/${locale}/calendar`,
      languages: {
        es: "/es/calendar",
        en: "/en/calendar",
        "x-default": "/es/calendar",
      },
    },
  };
}

export default async function CalendarPage({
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
    name: dict.calendar.title,
    description: dict.calendar.subtitle,
    inLanguage: locale,
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <CalendarWorkspace locale={locale} dict={dict} />
    </>
  );
}
