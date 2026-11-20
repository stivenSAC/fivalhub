import { notFound } from "next/navigation";
import { getDictionary, isValidLocale, LOCALES } from "@/i18n/config";

export function generateStaticParams() {
  return LOCALES.map((locale) => ({ locale }));
}

export default async function LocaleLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;

  if (!isValidLocale(locale)) {
    notFound();
  }

  const dict = getDictionary(locale);

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-[var(--border)] bg-[var(--surface)]">
        <div className="mx-auto max-w-7xl px-6 h-16 flex items-center justify-between">
          <span className="text-lg font-bold tracking-tight text-[var(--primary)]">
            {dict.brand.name}
          </span>
          <nav className="flex items-center gap-6 text-sm font-medium">
            <a href={`/${locale}/markets`} className="hover:text-[var(--primary)]">
              {dict.nav.markets}
            </a>
            <a href={`/${locale}/dashboard`} className="hover:text-[var(--primary)]">
              {dict.nav.dashboard}
            </a>
          </nav>
        </div>
      </header>
      <main className="flex-1 mx-auto w-full max-w-7xl px-6 py-10">
        {children}
      </main>
    </div>
  );
}
