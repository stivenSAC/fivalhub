import { RegisterForm } from "@/features/auth/register-form";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export default async function RegisterPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return (
    <section className="py-6">
      <RegisterForm locale={locale} dict={dict} />
    </section>
  );
}
