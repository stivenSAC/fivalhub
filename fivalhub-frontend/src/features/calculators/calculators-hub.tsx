"use client";

import * as React from "react";
import Link from "next/link";
import { ArrowRight, Bookmark, Calculator, Search, Trash2, X } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/features/auth/auth-provider";
import {
  ALL_CALCULATORS,
  CALCULATOR_CATEGORIES,
  CALCULATORS_BY_SLUG,
  type CalculatorCategory,
  type CalculatorDefinition,
} from "@/features/calculators/catalog";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { cn } from "@/lib/utils";
import {
  deleteSavedCalculation,
  listSavedCalculations,
  type SavedCalculation,
} from "@/services/calculators";

interface CalculatorsHubProps {
  locale: Locale;
  dict: Dictionary;
}

export function CalculatorsHub({ locale, dict }: CalculatorsHubProps) {
  const { user } = useAuth();
  const [selectedCategory, setSelectedCategory] = React.useState<CalculatorCategory | "all">("all");
  const [searchQuery, setSearchQuery] = React.useState("");
  const [savedItems, setSavedItems] = React.useState<SavedCalculation[]>([]);
  const [savedError, setSavedError] = React.useState<string | null>(null);

  React.useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const legacyTab = params.get("tab");
    if (legacyTab && CALCULATORS_BY_SLUG[legacyTab]) {
      window.location.replace(`/${locale}/calculators/${legacyTab}`);
    }
  }, [locale]);

  React.useEffect(() => {
    if (!user) {
      setSavedItems([]);
      return;
    }
    let cancelled = false;
    listSavedCalculations()
      .then((items) => {
        if (!cancelled) setSavedItems(items);
      })
      .catch(() => {
        if (!cancelled) setSavedItems([]);
      });
    return () => {
      cancelled = true;
    };
  }, [user]);

  const categoryCounts = React.useMemo(() => {
    const counts: Record<string, number> = {};
    for (const calc of ALL_CALCULATORS) {
      counts[calc.category] = (counts[calc.category] ?? 0) + 1;
    }
    return counts;
  }, []);

  const categoryLabelMap = React.useMemo(() => {
    const map: Record<string, string> = {};
    for (const cat of CALCULATOR_CATEGORIES) {
      map[cat.id] = cat.label[locale];
    }
    return map;
  }, [locale]);

  const normalizedQuery = searchQuery.trim().toLowerCase();

  const filteredCalculators = React.useMemo(() => {
    return ALL_CALCULATORS.filter((calc) => {
      if (selectedCategory !== "all" && calc.category !== selectedCategory) {
        return false;
      }
      if (!normalizedQuery) return true;
      const haystack = [
        calc.title[locale],
        calc.shortDescription[locale],
        calc.keywords,
        calc.slug.replace(/-/g, " "),
      ]
        .join(" ")
        .toLowerCase();
      return haystack.includes(normalizedQuery);
    });
  }, [selectedCategory, normalizedQuery, locale]);

  const showGrouped = selectedCategory === "all" && !normalizedQuery;

  const handleDeleteSaved = async (id: string) => {
    setSavedError(null);
    try {
      await deleteSavedCalculation(id);
      setSavedItems((prev) => prev.filter((item) => item.id !== id));
    } catch (err) {
      setSavedError(extractApiErrorMessage(err, dict.calculators.error));
    }
  };

  return (
    <div className="space-y-8">
      {/* Search + Category Filter Bar */}
      <div className="rounded-[8px] border border-[var(--border)] bg-[var(--surface)] p-4 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center gap-3">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--muted-foreground)]" />
            <input
              type="search"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder={dict.calculators.hubSearchPlaceholder}
              aria-label={dict.calculators.hubSearchPlaceholder}
              className="h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--background)] pl-9 pr-8 text-sm text-[var(--foreground)] placeholder:text-[var(--muted-foreground)] focus:border-[var(--primary)] focus:outline-none"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery("")}
                aria-label={dict.search.close}
                className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)] hover:text-[var(--foreground)] cursor-pointer"
              >
                <X className="h-3.5 w-3.5" />
              </button>
            )}
          </div>
          <div className="text-xs font-mono-num text-[var(--muted-foreground)] shrink-0">
            <strong className="text-[var(--foreground)]">{filteredCalculators.length}</strong>{" "}
            {dict.calculators.hubCountSuffix}
          </div>
        </div>

        <div
          className="flex flex-wrap items-center gap-1.5"
          role="tablist"
          aria-label={dict.calculators.title}
        >
          <button
            type="button"
            role="tab"
            aria-selected={selectedCategory === "all"}
            onClick={() => setSelectedCategory("all")}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-[6px] border px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer",
              selectedCategory === "all"
                ? "border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]"
                : "border-[var(--border)] bg-[var(--background)] text-[var(--muted-foreground)] hover:border-[var(--primary)]/50 hover:text-[var(--foreground)]",
            )}
          >
            <span>{dict.calculators.hubAllCategories}</span>
            <span className="font-mono-num opacity-80">({ALL_CALCULATORS.length})</span>
          </button>

          {CALCULATOR_CATEGORIES.map((category) => {
            const active = selectedCategory === category.id;
            return (
              <button
                key={category.id}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => setSelectedCategory(category.id)}
                className={cn(
                  "inline-flex items-center gap-1.5 rounded-[6px] border px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer",
                  active
                    ? "border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]"
                    : "border-[var(--border)] bg-[var(--background)] text-[var(--muted-foreground)] hover:border-[var(--primary)]/50 hover:text-[var(--foreground)]",
                )}
              >
                <span>{category.label[locale]}</span>
                <span className="font-mono-num opacity-80">({categoryCounts[category.id] ?? 0})</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Directory Listing */}
      {filteredCalculators.length === 0 ? (
        <div className="rounded-[8px] border border-[var(--border)] bg-[var(--surface)] p-8 text-center text-sm text-[var(--muted-foreground)]">
          {dict.calculators.hubEmptySearch}
        </div>
      ) : showGrouped ? (
        <div className="space-y-8">
          {CALCULATOR_CATEGORIES.map((category) => {
            const items = ALL_CALCULATORS.filter((c) => c.category === category.id);
            return (
              <section key={category.id} aria-labelledby={`cat-${category.id}`} className="space-y-3">
                <div className="flex flex-wrap items-baseline justify-between gap-2 border-b border-[var(--border)] pb-2">
                  <div>
                    <h2 id={`cat-${category.id}`} className="text-lg font-semibold tracking-tight">
                      {category.label[locale]}
                    </h2>
                    <p className="text-xs text-[var(--muted-foreground)]">
                      {category.description[locale]}
                    </p>
                  </div>
                  <Badge variant="secondary" className="font-mono-num">
                    {items.length} {dict.calculators.hubCategoryCount}
                  </Badge>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
                  {items.map((calc) => (
                    <CalculatorDirectoryCard
                      key={calc.slug}
                      calc={calc}
                      locale={locale}
                      categoryLabel={category.label[locale]}
                      ctaLabel={dict.calculators.hubOpenCalculator}
                    />
                  ))}
                </div>
              </section>
            );
          })}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {filteredCalculators.map((calc) => (
            <CalculatorDirectoryCard
              key={calc.slug}
              calc={calc}
              locale={locale}
              categoryLabel={categoryLabelMap[calc.category] ?? calc.category}
              ctaLabel={dict.calculators.hubOpenCalculator}
            />
          ))}
        </div>
      )}

      {/* User Saved Calculations */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Bookmark className="h-4 w-4 text-[var(--primary)]" />
            <CardTitle>{dict.calculators.savedTitle}</CardTitle>
          </div>
          {user && (
            <Badge variant="outline" className="font-mono-num">
              {savedItems.length}
            </Badge>
          )}
        </CardHeader>
        <CardContent className="space-y-3">
          {savedError && (
            <div
              role="alert"
              className="rounded-[6px] border border-red-500/30 bg-red-500/10 px-3 py-2 text-xs text-red-600 dark:text-red-400"
            >
              {savedError}
            </div>
          )}

          {!user ? (
            <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-[var(--muted-foreground)]">
              <span>{dict.calculators.loginToSave}</span>
              <Button asChild size="sm" variant="outline">
                <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
              </Button>
            </div>
          ) : savedItems.length === 0 ? (
            <p className="text-sm text-[var(--muted-foreground)]">{dict.calculators.savedEmpty}</p>
          ) : (
            <ul className="divide-y divide-[var(--border)]">
              {savedItems.map((item) => {
                const def = CALCULATORS_BY_SLUG[item.calculator_type];
                return (
                  <li
                    key={item.id}
                    className="flex flex-wrap items-center justify-between gap-3 py-2.5"
                  >
                    <div className="min-w-0 space-y-0.5">
                      <Link
                        href={`/${locale}/calculators/${item.calculator_type}`}
                        className="text-sm font-medium text-[var(--foreground)] hover:text-[var(--primary)] transition-colors"
                      >
                        {item.title}
                      </Link>
                      <div className="flex items-center gap-2 text-xs text-[var(--muted-foreground)]">
                        <Badge variant="secondary">
                          {def ? def.title[locale] : item.calculator_type}
                        </Badge>
                        <span className="font-mono-num">
                          {item.created_at.slice(0, 10)}
                        </span>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button asChild size="sm" variant="ghost">
                        <Link href={`/${locale}/calculators/${item.calculator_type}`}>
                          {dict.calculators.hubOpenCalculator}
                        </Link>
                      </Button>
                      <Button
                        type="button"
                        size="sm"
                        variant="ghost"
                        onClick={() => handleDeleteSaved(item.id)}
                        aria-label={dict.calculators.deleteSaved}
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </Button>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

interface CalculatorDirectoryCardProps {
  calc: CalculatorDefinition;
  locale: Locale;
  categoryLabel: string;
  ctaLabel: string;
}

function CalculatorDirectoryCard({
  calc,
  locale,
  categoryLabel,
  ctaLabel,
}: CalculatorDirectoryCardProps) {
  return (
    <Link
      href={`/${locale}/calculators/${calc.slug}`}
      className="group flex flex-col justify-between rounded-[8px] border border-[var(--border)] bg-[var(--surface)] p-4 transition-colors hover:border-[var(--primary)]"
    >
      <div className="space-y-2">
        <div className="flex items-center justify-between gap-2">
          <Badge variant="outline" className="text-[11px] font-normal">
            {categoryLabel}
          </Badge>
          <Calculator className="h-3.5 w-3.5 text-[var(--muted-foreground)] group-hover:text-[var(--primary)] transition-colors" />
        </div>
        <h3 className="text-sm font-semibold tracking-tight text-[var(--foreground)] group-hover:text-[var(--primary)] transition-colors">
          {calc.title[locale]}
        </h3>
        <p className="text-xs leading-relaxed text-[var(--muted-foreground)] line-clamp-2">
          {calc.shortDescription[locale]}
        </p>
      </div>

      <div className="mt-4 flex items-center justify-between border-t border-[var(--border)] pt-2.5 text-xs font-medium text-[var(--primary)]">
        <span>{ctaLabel}</span>
        <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
      </div>
    </Link>
  );
}
