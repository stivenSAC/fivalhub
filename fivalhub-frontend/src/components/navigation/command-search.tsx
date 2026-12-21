"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, Calculator, Search, X } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { ALL_CALCULATORS } from "@/features/calculators/catalog";
import type { Dictionary, Locale } from "@/i18n/config";
import { cn } from "@/lib/utils";
import type { CalculatorTypeEnum } from "@/services/calculators";
import { searchInstruments, type InstrumentListItem } from "@/services/markets";

interface CommandSearchProps {
  locale: Locale;
  dict: Dictionary;
}

interface CalculatorShortcut {
  slug: CalculatorTypeEnum;
  label: string;
  keywords: string;
}

type SearchEntry =
  | { kind: "instrument"; item: InstrumentListItem }
  | { kind: "calculator"; calc: CalculatorShortcut };

export function CommandSearch({ locale, dict }: CommandSearchProps) {
  const router = useRouter();
  const [open, setOpen] = React.useState(false);
  const [query, setQuery] = React.useState("");
  const [instruments, setInstruments] = React.useState<InstrumentListItem[]>([]);
  const [loading, setLoading] = React.useState(false);
  const [selectedIndex, setSelectedIndex] = React.useState(0);
  const inputRef = React.useRef<HTMLInputElement | null>(null);

  const calculatorCatalog: CalculatorShortcut[] = React.useMemo(
    () =>
      ALL_CALCULATORS.map((calc) => ({
        slug: calc.slug,
        label: calc.title[locale],
        keywords: `${calc.keywords} ${calc.shortDescription[locale]} ${calc.slug.replace(/-/g, " ")}`,
      })),
    [locale],
  );

  const matchedCalculators = React.useMemo(() => {
    const trimmed = query.trim().toLowerCase();
    if (!trimmed) return calculatorCatalog.slice(0, 4);
    return calculatorCatalog
      .filter(
        (c) =>
          c.label.toLowerCase().includes(trimmed) ||
          c.keywords.toLowerCase().includes(trimmed),
      )
      .slice(0, 6);
  }, [calculatorCatalog, query]);

  const flatEntries: SearchEntry[] = React.useMemo(
    () => [
      ...instruments.map((item): SearchEntry => ({ kind: "instrument", item })),
      ...matchedCalculators.map((calc): SearchEntry => ({ kind: "calculator", calc })),
    ],
    [instruments, matchedCalculators],
  );

  React.useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((prev) => !prev);
      } else if (e.key === "Escape") {
        setOpen(false);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  React.useEffect(() => {
    if (!open) return;
    setTimeout(() => inputRef.current?.focus(), 20);
  }, [open]);

  React.useEffect(() => {
    if (!open) return;
    const trimmed = query.trim();
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await searchInstruments({ search: trimmed || undefined });
        setInstruments(res.results.slice(0, 8));
        setSelectedIndex(0);
      } finally {
        setLoading(false);
      }
    }, 180);
    return () => clearTimeout(timer);
  }, [query, open]);

  const navigateToInstrument = (slug: string) => {
    setOpen(false);
    setQuery("");
    router.push(`/${locale}/instruments/${slug}`);
  };

  const navigateToCalculator = (slug: CalculatorTypeEnum) => {
    setOpen(false);
    setQuery("");
    router.push(`/${locale}/calculators/${slug}`);
  };

  const handleInputKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIndex((prev) => Math.min(prev + 1, Math.max(flatEntries.length - 1, 0)));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIndex((prev) => Math.max(prev - 1, 0));
    } else if (e.key === "Enter" && flatEntries[selectedIndex]) {
      e.preventDefault();
      const entry = flatEntries[selectedIndex];
      if (entry.kind === "instrument") {
        navigateToInstrument(entry.item.slug);
      } else {
        navigateToCalculator(entry.calc.slug);
      }
    }
  };

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="inline-flex items-center gap-2 h-8 w-8 xl:w-64 justify-center xl:justify-start rounded-[6px] border border-[var(--border)] bg-[var(--background)] px-2 xl:px-2.5 text-xs text-[var(--muted-foreground)] hover:border-[var(--primary)]/50 transition-colors cursor-pointer"
        aria-label={dict.header.searchPlaceholder}
      >
        <Search className="h-3.5 w-3.5 shrink-0" />
        <span className="hidden xl:inline truncate flex-1 text-left">
          {dict.header.searchPlaceholder}
        </span>
        <kbd className="hidden xl:inline rounded border border-[var(--border)] bg-[var(--surface)] px-1.5 py-0.5 text-[10px] font-mono">
          {dict.header.searchShortcut}
        </kbd>
      </button>

      {open && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center bg-black/45 pt-20 px-4"
          role="dialog"
          aria-modal="true"
          aria-label={dict.search.dialogTitle}
          onClick={() => setOpen(false)}
        >
          <div
            className="w-full max-w-xl rounded-[8px] border border-[var(--border)] bg-[var(--surface)] overflow-hidden shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 border-b border-[var(--border)] px-3.5 h-12">
              <Search className="h-4 w-4 text-[var(--muted-foreground)] shrink-0" />
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={handleInputKeyDown}
                placeholder={dict.header.searchPlaceholder}
                className="flex-1 bg-transparent text-sm text-[var(--foreground)] placeholder:text-[var(--muted-foreground)] focus:outline-none"
              />
              <button
                type="button"
                onClick={() => setOpen(false)}
                aria-label={dict.search.close}
                className="text-[var(--muted-foreground)] hover:text-[var(--foreground)] cursor-pointer"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="max-h-96 overflow-y-auto p-2 space-y-3">
              {loading && instruments.length === 0 ? (
                <div className="px-3 py-6 text-center text-xs text-[var(--muted-foreground)]">
                  {dict.search.searching}
                </div>
              ) : flatEntries.length === 0 ? (
                <div className="px-3 py-6 text-center text-xs text-[var(--muted-foreground)]">
                  {dict.search.noResults}
                </div>
              ) : (
                <>
                  {instruments.length > 0 && (
                    <div>
                      <p className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                        {dict.search.instrumentsGroup}
                      </p>
                      <ul className="space-y-0.5">
                        {instruments.map((item, idx) => (
                          <li key={item.id}>
                            <button
                              type="button"
                              onClick={() => navigateToInstrument(item.slug)}
                              className={cn(
                                "w-full flex items-center justify-between gap-3 rounded-[6px] px-3 py-2 text-left text-sm transition-colors cursor-pointer",
                                idx === selectedIndex
                                  ? "bg-[var(--surface-muted)] text-[var(--foreground)]"
                                  : "hover:bg-[var(--surface-muted)]/60",
                              )}
                            >
                              <div className="min-w-0 flex items-center gap-2.5">
                                <span className="font-mono-num text-xs font-semibold text-[var(--primary)] w-16 shrink-0">
                                  {item.ticker ?? item.slug.slice(0, 6).toUpperCase()}
                                </span>
                                <span className="truncate font-medium">{item.name}</span>
                              </div>
                              <div className="flex items-center gap-2 shrink-0">
                                <Badge variant="outline">{item.instrument_type}</Badge>
                                <span className="text-xs font-mono-num text-[var(--muted-foreground)]">
                                  {item.currency}
                                </span>
                                <ArrowRight className="h-3.5 w-3.5 text-[var(--muted-foreground)]" />
                              </div>
                            </button>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {matchedCalculators.length > 0 && (
                    <div>
                      <p className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                        {dict.search.calculatorsGroup}
                      </p>
                      <ul className="space-y-0.5">
                        {matchedCalculators.map((calc, calcIdx) => {
                          const globalIdx = instruments.length + calcIdx;
                          return (
                            <li key={calc.slug}>
                              <button
                                type="button"
                                onClick={() => navigateToCalculator(calc.slug)}
                                className={cn(
                                  "w-full flex items-center justify-between gap-3 rounded-[6px] px-3 py-2 text-left text-sm transition-colors cursor-pointer",
                                  globalIdx === selectedIndex
                                    ? "bg-[var(--surface-muted)] text-[var(--foreground)]"
                                    : "hover:bg-[var(--surface-muted)]/60",
                                )}
                              >
                                <div className="min-w-0 flex items-center gap-2.5">
                                  <Calculator className="h-3.5 w-3.5 text-[var(--primary)] shrink-0" />
                                  <span className="truncate font-medium">{calc.label}</span>
                                </div>
                                <div className="flex items-center gap-2 shrink-0">
                                  <Badge variant="secondary">{dict.search.calculatorBadge}</Badge>
                                  <ArrowRight className="h-3.5 w-3.5 text-[var(--muted-foreground)]" />
                                </div>
                              </button>
                            </li>
                          );
                        })}
                      </ul>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
