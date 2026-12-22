import { ALL_CALCULATORS, CALCULATOR_CATEGORIES } from "@/features/calculators/catalog";

export const dynamic = "force-static";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://fivalhub.io";

export function GET() {
  const lines: string[] = [
    "# FivalHub",
    "",
    "> Comprehensive, bilingual (ES/EN), and 100% deterministic financial hub combining global market quotes, historical OHLCV charts, 35 exact Decimal financial calculators, macro indicators, curated news, economic calendar, broker directory, and financial academy.",
    "",
    `- Canonical URL: ${SITE_URL}`,
    `- Sitemap: ${SITE_URL}/sitemap.xml`,
    `- Languages: Spanish (${SITE_URL}/es) and English (${SITE_URL}/en)`,
    "- Precision standard: All financial calculations execute server-side using exact Python Decimal arithmetic (zero binary floating-point drift).",
    "- Market data provenance: Every quote and macro indicator carries explicit source attribution and UTC timestamps (Yahoo Finance, CoinGecko, Open ER-API / ECB, World Bank, and official RSS financial feeds).",
    "",
    "## Core Public Hubs",
    "",
    `- [Global Markets (ES)](${SITE_URL}/es/markets) | [Global Markets (EN)](${SITE_URL}/en/markets): 470+ stocks, ETFs, indices, cryptocurrencies, FX pairs, bonds, commodities, and REITs.`,
    `- [35 Financial Calculators Hub (ES)](${SITE_URL}/es/calculators) | [35 Financial Calculators Hub (EN)](${SITE_URL}/en/calculators): Deterministic calculators across 6 financial categories.`,
    `- [Instrument Comparator (ES)](${SITE_URL}/es/compare) | [Instrument Comparator (EN)](${SITE_URL}/en/compare): Compare 2 to 5 instruments on a base-100 normalized chart with currency transparency.`,
    `- [Macro Economy (ES)](${SITE_URL}/es/economy) | [Macro Economy (EN)](${SITE_URL}/en/economy): Official World Bank inflation, GDP, unemployment, and policy series across 12 economies.`,
    `- [Financial News (ES)](${SITE_URL}/es/news) | [Financial News (EN)](${SITE_URL}/en/news): Curated market headlines with explicit publisher attribution.`,
    `- [Economic Calendar (ES)](${SITE_URL}/es/calendar) | [Economic Calendar (EN)](${SITE_URL}/en/calendar): Scheduled macro releases and central-bank events adapted to user timezone.`,
    `- [Brokers Directory (ES)](${SITE_URL}/es/brokers) | [Brokers Directory (EN)](${SITE_URL}/en/brokers): Side-by-side comparison of regulation, commissions, and country availability.`,
    `- [Financial Academy & Glossary (ES)](${SITE_URL}/es/academy) | [Financial Academy & Glossary (EN)](${SITE_URL}/en/academy): Structured investing courses and bilingual financial glossary.`,
    "",
    "## Deterministic Financial Calculators (35 Tools · ES & EN)",
    "",
  ];

  for (const cat of CALCULATOR_CATEGORIES) {
    lines.push(`### ${cat.label.en} / ${cat.label.es}`);
    const items = ALL_CALCULATORS.filter((c) => c.category === cat.id);
    for (const calc of items) {
      lines.push(
        `- [${calc.title.en}](${SITE_URL}/en/calculators/${calc.slug}) | [${calc.title.es}](${SITE_URL}/es/calculators/${calc.slug}): ${calc.answerSummary.en}`,
      );
    }
    lines.push("");
  }

  return new Response(lines.join("\n"), {
    headers: {
      "Content-Type": "text/plain; charset=utf-8",
      "Cache-Control": "public, max-age=86400",
    },
  });
}
