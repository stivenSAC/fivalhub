import { DashboardClient } from "@/features/auth/dashboard-client";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export default async function DashboardPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return <DashboardClient locale={locale} dict={dict} />;
}
