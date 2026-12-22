import type { Metadata } from "next";
import { LoginForm } from "@/features/auth/login-form";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export const metadata: Metadata = {
  robots: { index: false, follow: false },
};

export default async function LoginPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return (
    <section className="py-6">
      <LoginForm locale={locale} dict={dict} />
    </section>
  );
}
