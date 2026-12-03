import { PersonalFinanceWorkspace } from "@/features/finance/personal-finance-workspace";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export default async function PersonalFinancePage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return <PersonalFinanceWorkspace locale={locale} dict={dict} />;
}
