import type { MetadataRoute } from "next";
import { CALCULATOR_SLUGS } from "@/features/calculators/catalog";
import { LOCALES } from "@/i18n/config";
import { searchInstruments } from "@/services/markets";

export const dynamic = "force-dynamic";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://fivalhub.io";
const MAX_INSTRUMENT_PAGES = 50;
const PAGE_BATCH_SIZE = 5;

async function fetchAllInstrumentSlugs(): Promise<string[]> {
  const firstPage = await searchInstruments({ page: 1 });
  const slugs = new Set<string>();
  for (const item of firstPage.results) {
    slugs.add(item.slug);
  }

  const pageSize = firstPage.results.length;
  if (!pageSize || firstPage.count <= pageSize) {
    return Array.from(slugs);
  }

  const totalPages = Math.min(Math.ceil(firstPage.count / pageSize), MAX_INSTRUMENT_PAGES);
  for (let start = 2; start <= totalPages; start += PAGE_BATCH_SIZE) {
    const batchPages: number[] = [];
    for (let p = start; p < start + PAGE_BATCH_SIZE && p <= totalPages; p += 1) {
      batchPages.push(p);
    }
    const responses = await Promise.all(batchPages.map((page) => searchInstruments({ page })));
    for (const res of responses) {
      for (const item of res.results) {
        slugs.add(item.slug);
      }
    }
  }

  return Array.from(slugs);
}

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const now = new Date();
  const staticPaths = [
    "",
    "/markets",
    "/compare",
    "/calculators",
    "/economy",
    "/news",
    "/calendar",
    "/brokers",
    "/academy",
  ];
  const entries: MetadataRoute.Sitemap = [];

  for (const locale of LOCALES) {
    for (const path of staticPaths) {
      entries.push({
        url: `${SITE_URL}/${locale}${path}`,
        lastModified: now,
        changeFrequency: path === "/markets" || path === "/news" ? "hourly" : "weekly",
        priority: path === "" ? 1.0 : path === "/calculators" ? 0.9 : 0.8,
      });
    }

    for (const slug of CALCULATOR_SLUGS) {
      entries.push({
        url: `${SITE_URL}/${locale}/calculators/${slug}`,
        lastModified: now,
        changeFrequency: "monthly",
        priority: 0.85,
      });
    }
  }

  try {
    const instrumentSlugs = await fetchAllInstrumentSlugs();
    for (const slug of instrumentSlugs) {
      for (const locale of LOCALES) {
        entries.push({
          url: `${SITE_URL}/${locale}/instruments/${slug}`,
          lastModified: now,
          changeFrequency: "daily",
          priority: 0.7,
        });
      }
    }
  } catch {
    // Graceful fallback if backend is momentarily unreachable during sitemap generation
  }

  return entries;
}
