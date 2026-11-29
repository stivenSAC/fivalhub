import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { DEFAULT_LOCALE, getDictionary, isValidLocale } from "@/i18n/config";

export default async function MarketsPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale: rawLocale } = await params;
  const locale = isValidLocale(rawLocale) ? rawLocale : DEFAULT_LOCALE;
  const dict = getDictionary(locale);

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold tracking-tight">{dict.markets.title}</h1>
          <p className="text-sm text-[var(--muted-foreground)]">{dict.markets.subtitle}</p>
        </div>
        <Badge variant="warning">{dict.markets.statusBadge}</Badge>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>{dict.markets.emptyTitle}</CardTitle>
          <CardDescription>{dict.markets.emptyDescription}</CardDescription>
        </CardHeader>
        <CardContent />
      </Card>
    </section>
  );
}
