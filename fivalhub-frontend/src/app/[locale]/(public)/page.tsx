import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { DensityPreview } from "@/features/markets/density-preview";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";
import { getBackendHealth } from "@/services/health";

export default async function HomePage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);
  const health = await getBackendHealth();

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4 border-b border-[var(--border)] pb-5">
        <div className="space-y-1">
          <h1 className="text-2xl font-bold tracking-tight">{dict.home.title}</h1>
          <p className="text-sm text-[var(--muted-foreground)] max-w-2xl">
            {dict.home.subtitle}
          </p>
        </div>

        <div className="inline-flex items-center gap-2 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-3 py-1.5 text-xs">
          <span className="font-medium text-[var(--muted-foreground)]">
            {dict.home.backendStatus}:
          </span>
          {health?.status === "ok" ? (
            <Badge variant="bullish">
              {dict.home.statusOk} (v{health.version})
            </Badge>
          ) : (
            <Badge variant="bearish">{dict.home.statusError}</Badge>
          )}
        </div>
      </div>

      <DensityPreview locale={locale} dict={dict} />

      <Card>
        <CardHeader>
          <CardTitle>{dict.home.quickActionsTitle}</CardTitle>
          <CardDescription>{dict.home.quickActionsSubtitle}</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-2">
          <Button asChild>
            <Link href={`/${locale}/register`}>{dict.nav.register}</Link>
          </Button>
          <Button asChild variant="outline">
            <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
          </Button>
          <Button asChild variant="outline">
            <Link href={`/${locale}/verify-email`}>{dict.auth.verifyTitle}</Link>
          </Button>
          <Button asChild variant="secondary">
            <Link href={`/${locale}/dashboard`}>{dict.nav.dashboard}</Link>
          </Button>
        </CardContent>
      </Card>
    </section>
  );
}
