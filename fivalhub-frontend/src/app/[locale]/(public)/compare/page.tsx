import type { Metadata } from "next";
import { ComparatorWorkspace } from "@/features/instruments/comparator-workspace";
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

  return (
    <section className="space-y-5">
      <div className="border-b border-[var(--border)] pb-4">
        <h1 className="text-2xl font-bold tracking-tight">{dict.compare.title}</h1>
        <p className="text-sm text-[var(--muted-foreground)]">{dict.compare.subtitle}</p>
      </div>

      <ComparatorWorkspace locale={locale} dict={dict} />
    </section>
  );
}
