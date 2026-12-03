import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { NewsWorkspace } from "@/features/news/news-workspace";
import { getDictionary } from "@/i18n/config";

describe("Phase 6B Financial News UI", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders news cards with visible source attribution and direct external link", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => [
          {
            id: "art-1",
            title: "Apple Reports Record Quarter",
            summary: "Summary of Apple Q4 earnings release.",
            original_url: "https://www.reuters.com/apple-q4",
            published_at: "2026-12-02T16:00:00Z",
            language: "en",
            category: "EARNINGS",
            source_name: "Reuters Finance RSS",
            source_code: "reuters_rss",
            source_website: "https://www.reuters.com",
            license_type: "RSS_SUMMARY_ONLY",
            attribution_required: true,
            related_instruments: [
              { id: "i1", name: "Apple Inc.", slug: "apple-inc" },
            ],
          },
        ],
      }),
    );

    render(<NewsWorkspace locale="es" dict={dict} />);

    expect(await screen.findByText("Apple Reports Record Quarter")).toBeInTheDocument();
    expect(screen.getByText("Reuters Finance RSS")).toBeInTheDocument();
    expect(screen.getByText("Apple Inc.")).toBeInTheDocument();
    const link = screen.getByRole("link", { name: new RegExp(dict.news.readOriginal) });
    expect(link).toHaveAttribute("href", "https://www.reuters.com/apple-q4");
    expect(link).toHaveAttribute("target", "_blank");
  });
});
