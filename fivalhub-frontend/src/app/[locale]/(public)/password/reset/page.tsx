import type { Metadata } from "next";
import { PasswordResetRequestForm } from "@/features/auth/password-reset-request-form";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export const metadata: Metadata = {
  robots: { index: false, follow: false },
};

export default async function PasswordResetRequestPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return (
    <section className="py-6">
      <PasswordResetRequestForm locale={locale} dict={dict} />
    </section>
  );
}
