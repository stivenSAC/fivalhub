import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type EconomicEvent = components["schemas"]["EconomicEvent"];
export type CalendarCategory = components["schemas"]["CalendarCategoryEnum"];
export type EventImportance = components["schemas"]["ImportanceEnum"];

export function listCalendarEvents(params?: {
  tz?: string;
  start_date?: string;
  end_date?: string;
  country_code?: string;
  category?: CalendarCategory;
  importance?: EventImportance;
}): Promise<EconomicEvent[]> {
  const sp = new URLSearchParams();
  if (params?.tz) sp.set("tz", params.tz);
  if (params?.start_date) sp.set("start_date", params.start_date);
  if (params?.end_date) sp.set("end_date", params.end_date);
  if (params?.country_code) sp.set("country_code", params.country_code);
  if (params?.category) sp.set("category", params.category);
  if (params?.importance) sp.set("importance", params.importance);
  const qs = sp.toString() ? `?${sp.toString()}` : "";
  return apiFetch<EconomicEvent[]>(`/calendar/events/${qs}`, { method: "GET" });
}
