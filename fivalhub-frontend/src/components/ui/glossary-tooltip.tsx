"use client";

import * as React from "react";
import Link from "next/link";
import { HelpCircle } from "lucide-react";
import { useAuth } from "@/features/auth/auth-provider";
import type { Locale } from "@/i18n/config";
import { getGlossaryTerm, type GlossaryTerm } from "@/services/academy";

interface GlossaryTooltipProps {
  slug: string;
  locale: Locale;
  fallbackText?: string;
  moreLabel?: string;
}

/**
 * Interactive financial glossary tooltip linked to Essential Mode.
 * Only renders when densityMode === "essential" so Pro Mode stays uncluttered.
 */
export function GlossaryTooltip({
  slug,
  locale,
  fallbackText,
  moreLabel,
}: GlossaryTooltipProps) {
  const { densityMode } = useAuth();
  const [open, setOpen] = React.useState(false);
  const [term, setTerm] = React.useState<GlossaryTerm | null>(null);

  React.useEffect(() => {
    if (!open || term) return;
    let cancelled = false;
    getGlossaryTerm(slug)
      .then((data) => {
        if (!cancelled) setTerm(data);
      })
      .catch(() => {
        // Fallback text handles missing term silently
      });
    return () => {
      cancelled = true;
    };
  }, [open, slug, term]);

  if (densityMode !== "essential") {
    return null;
  }

  const definition = term
    ? locale === "es"
      ? term.short_definition_es
      : term.short_definition_en
    : fallbackText;

  return (
    <span className="relative inline-flex items-center align-middle ml-1">
      <button
        type="button"
        aria-label={slug}
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
        className="inline-flex items-center text-[var(--muted-foreground)] hover:text-[var(--primary)] cursor-pointer"
      >
        <HelpCircle className="h-3.5 w-3.5" />
      </button>
      {open && (
        <div
          role="tooltip"
          className="absolute left-0 top-5 z-30 w-64 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] p-2.5 text-xs shadow-md"
        >
          <p className="text-[var(--foreground)] leading-snug">{definition ?? "—"}</p>
          <Link
            href={`/${locale}/academy?term=${encodeURIComponent(slug)}`}
            className="mt-1.5 inline-block text-[11px] font-medium text-[var(--primary)] hover:underline"
          >
            {moreLabel ?? (locale === "es" ? "Ver en glosario" : "View in glossary")}
          </Link>
        </div>
      )}
    </span>
  );
}
