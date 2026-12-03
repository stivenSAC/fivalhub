"use client";

import * as React from "react";
import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import {
  listCalendarEvents,
  type CalendarCategory,
  type EconomicEvent,
  type EventImportance,
} from "@/services/calendar";

interface CalendarWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
}

const CATEGORIES: CalendarCategory[] = ["MACRO", "EARNINGS", "CENTRAL_BANK", "HOLIDAY"];
const COMMON_TIMEZONES = [
  "UTC",
  "America/New_York",
  "America/Bogota",
  "America/Mexico_City",
  "Europe/Madrid",
  "Europe/London",
  "Asia/Tokyo",
];

function detectBrowserTimezone(): string {
  try {
    return Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
  } catch {
    return "UTC";
  }
}

export function CalendarWorkspace({ locale, dict }: CalendarWorkspaceProps) {
  const [tz, setTz] = React.useState<string>(() => detectBrowserTimezone());
  const [category, setCategory] = React.useState<CalendarCategory | "">("");
  const [importance, setImportance] = React.useState<EventImportance | "">("");
  const [events, setEvents] = React.useState<EconomicEvent[]>([]);
  const [error, setError] = React.useState<string | null>(null);

  const tzOptions = React.useMemo(() => {
    return COMMON_TIMEZONES.includes(tz) ? COMMON_TIMEZONES : [tz, ...COMMON_TIMEZONES];
  }, [tz]);

  React.useEffect(() => {
    let cancelled = false;
    setError(null);
    listCalendarEvents({
      tz,
      category: category || undefined,
      importance: importance || undefined,
    })
      .then((rows) => {
        if (!cancelled) setEvents(rows);
      })
      .catch((err) => {
        if (!cancelled) setError(extractApiErrorMessage(err, dict.calendar.errorGeneric));
      });
    return () => {
      cancelled = true;
    };
  }, [tz, category, importance, dict.calendar.errorGeneric]);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-[var(--foreground)]">
          {dict.calendar.title}
        </h1>
        <p className="text-sm text-[var(--muted-foreground)]">{dict.calendar.subtitle}</p>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-1.5" role="tablist">
          <Button
            type="button"
            role="tab"
            aria-selected={category === ""}
            size="sm"
            variant={category === "" ? "default" : "outline"}
            onClick={() => setCategory("")}
          >
            {dict.calendar.allCategories}
          </Button>
          {CATEGORIES.map((cat) => (
            <Button
              key={cat}
              type="button"
              role="tab"
              aria-selected={category === cat}
              size="sm"
              variant={category === cat ? "default" : "outline"}
              onClick={() => setCategory(cat)}
            >
              {cat}
            </Button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            aria-label={dict.calendar.colImportance}
            value={importance}
            onChange={(e) => setImportance(e.target.value as EventImportance | "")}
            className="h-9 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2.5 text-xs"
          >
            <option value="">{dict.calendar.allImportances}</option>
            <option value="HIGH">HIGH</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="LOW">LOW</option>
          </select>

          <select
            aria-label={dict.calendar.timezoneLabel}
            value={tz}
            onChange={(e) => setTz(e.target.value)}
            className="h-9 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2.5 text-xs font-mono-num"
          >
            {tzOptions.map((zone) => (
              <option key={zone} value={zone}>
                {zone}
              </option>
            ))}
          </select>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
        >
          {error}
        </div>
      )}

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>{dict.calendar.title}</CardTitle>
          <Badge variant="outline" className="font-mono-num">
            {tz}
          </Badge>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          {events.length === 0 ? (
            <p className="text-xs text-[var(--muted-foreground)]">{dict.calendar.empty}</p>
          ) : (
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-[var(--border)] text-[11px] text-[var(--muted-foreground)]">
                  <th className="py-2 pr-3 font-medium">{dict.calendar.colTime}</th>
                  <th className="py-2 px-2 font-medium">{dict.calendar.colCountry}</th>
                  <th className="py-2 px-2 font-medium">{dict.calendar.colEvent}</th>
                  <th className="py-2 px-2 font-medium">{dict.calendar.colImportance}</th>
                  <th className="py-2 px-2 text-right font-medium">{dict.calendar.colPrevious}</th>
                  <th className="py-2 px-2 text-right font-medium">{dict.calendar.colConsensus}</th>
                  <th className="py-2 pl-2 text-right font-medium">{dict.calendar.colActual}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border)] text-xs">
                {events.map((ev) => (
                  <tr key={ev.id}>
                    <td className="py-2.5 pr-3 font-mono-num whitespace-nowrap">
                      {ev.scheduled_at_local.slice(0, 16).replace("T", " ")}
                    </td>
                    <td className="px-2 font-mono-num">
                      {ev.country_code}
                      {ev.currency ? ` · ${ev.currency}` : ""}
                    </td>
                    <td className="px-2">
                      <div className="font-semibold">
                        {ev.instrument_slug ? (
                          <Link
                            href={`/${locale}/instruments/${ev.instrument_slug}`}
                            className="hover:text-[var(--primary)] hover:underline"
                          >
                            {ev.title}
                          </Link>
                        ) : (
                          ev.title
                        )}
                      </div>
                      <div className="text-[11px] text-[var(--muted-foreground)]">
                        {ev.category} · {ev.source_name}
                      </div>
                    </td>
                    <td className="px-2">
                      <Badge
                        variant={
                          ev.importance === "HIGH"
                            ? "bearish"
                            : ev.importance === "MEDIUM"
                              ? "default"
                              : "outline"
                        }
                      >
                        {ev.importance}
                      </Badge>
                    </td>
                    <td className="px-2 text-right font-mono-num">{ev.previous_value || "—"}</td>
                    <td className="px-2 text-right font-mono-num">{ev.consensus_value || "—"}</td>
                    <td className="pl-2 text-right font-mono-num font-semibold">
                      {ev.actual_value || "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
