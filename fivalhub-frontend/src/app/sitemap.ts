import type { MetadataRoute } from "next";
import { CALCULATOR_SLUGS } from "@/features/calculators/catalog";
import { LOCALES } from "@/i18n/config";
import { searchInstruments } from "@/services/markets";

export const dynamic = "force-dynamic";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://fivalhub.io";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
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
        lastModified: new Date(),
        changeFrequency: path === "/markets" || path === "/news" ? "hourly" : "weekly",
        priority: path === "" ? 1.0 : path === "/calculators" ? 0.9 : 0.8,
      });
    }

    for (const slug of CALCULATOR_SLUGS) {
      entries.push({
        url: `${SITE_URL}/${locale}/calculators/${slug}`,
        lastModified: new Date(),
        changeFrequency: "monthly",
        priority: 0.85,
      });
    }
  }

  try {
    const instruments = await searchInstruments();
    for (const item of instruments.results) {
      for (const locale of LOCALES) {
        entries.push({
          url: `${SITE_URL}/${locale}/instruments/${item.slug}`,
          lastModified: new Date(),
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
