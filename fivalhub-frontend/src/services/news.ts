import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type NewsSource = components["schemas"]["NewsSource"];
export type NewsArticle = components["schemas"]["NewsArticle"];
export type NewsCategory = components["schemas"]["NewsCategoryEnum"];

export function listNewsArticles(params?: {
  language?: string;
  category?: NewsCategory;
  instrument?: string;
  source?: string;
  q?: string;
}): Promise<NewsArticle[]> {
  const sp = new URLSearchParams();
  if (params?.language) sp.set("language", params.language);
  if (params?.category) sp.set("category", params.category);
  if (params?.instrument) sp.set("instrument", params.instrument);
  if (params?.source) sp.set("source", params.source);
  if (params?.q) sp.set("q", params.q);
  const qs = sp.toString() ? `?${sp.toString()}` : "";
  return apiFetch<NewsArticle[]>(`/news/${qs}`, { method: "GET" });
}

export function listNewsSources(): Promise<NewsSource[]> {
  return apiFetch<NewsSource[]>("/news/sources/", { method: "GET" });
}
