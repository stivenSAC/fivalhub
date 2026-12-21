import type { MetadataRoute } from "next";
import { LOCALES } from "@/i18n/config";
import { searchInstruments } from "@/services/markets";

export const dynamic = "force-dynamic";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const staticPaths = ["", "/markets", "/compare", "/calculators", "/login", "/register"];
  const entries: MetadataRoute.Sitemap = [];

  for (const locale of LOCALES) {
    for (const path of staticPaths) {
      entries.push({
        url: `${SITE_URL}/${locale}${path}`,
        lastModified: new Date(),
        changeFrequency: path === "/markets" ? "hourly" : "weekly",
        priority: path === "" ? 1.0 : 0.8,
      });
    }
  }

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

  return entries;
}
