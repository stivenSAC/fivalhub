import { AlertsWorkspace } from "@/features/alerts/alerts-workspace";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export default async function AlertsPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return <AlertsWorkspace locale={locale} dict={dict} />;
}
