import { getDictionary, isValidLocale, DEFAULT_LOCALE } from "@/i18n/config";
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
      <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-8 shadow-sm">
        <h1 className="text-2xl font-bold tracking-tight">{dict.home.title}</h1>
        <p className="mt-2 text-slate-600">{dict.home.subtitle}</p>

        <div className="mt-6 inline-flex items-center gap-2 rounded-lg border border-[var(--border)] px-4 py-2 text-sm">
          <span className="font-medium">{dict.home.backendStatus}:</span>
          {health?.status === "ok" ? (
            <span className="font-semibold text-[var(--positive)]">
              {dict.home.statusOk} (v{health.version})
            </span>
          ) : (
            <span className="font-semibold text-[var(--negative)]">
              {dict.home.statusError}
            </span>
          )}
        </div>
      </div>
    </section>
  );
}
