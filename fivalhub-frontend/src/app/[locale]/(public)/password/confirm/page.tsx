import type { Metadata } from "next";
import { Suspense } from "react";
import { Skeleton } from "@/components/ui/skeleton";
import { PasswordResetConfirmForm } from "@/features/auth/password-reset-confirm-form";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export const metadata: Metadata = {
  robots: { index: false, follow: false },
};

export default async function PasswordResetConfirmPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return (
    <section className="py-6">
      <Suspense fallback={<Skeleton className="mx-auto h-64 w-full max-w-md" />}>
        <PasswordResetConfirmForm locale={locale} dict={dict} />
      </Suspense>
    </section>
  );
}
