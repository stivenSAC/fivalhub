"use client";

import * as React from "react";
import Link from "next/link";
import { ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import {
  listNewsArticles,
  type NewsArticle,
  type NewsCategory,
} from "@/services/news";

interface NewsWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
}

const CATEGORIES: NewsCategory[] = [
  "MARKETS",
  "MACRO",
  "CRYPTO",
  "EARNINGS",
  "PERSONAL_FINANCE",
  "GENERAL",
];

export function NewsWorkspace({ locale, dict }: NewsWorkspaceProps) {
  const [selectedCategory, setSelectedCategory] = React.useState<NewsCategory | "">("");
  const [search, setSearch] = React.useState("");
  const [articles, setArticles] = React.useState<NewsArticle[]>([]);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    let cancelled = false;
    setError(null);
    listNewsArticles({
      category: selectedCategory || undefined,
      q: search.trim() || undefined,
    })
      .then((rows) => {
        if (!cancelled) setArticles(rows);
      })
      .catch((err) => {
        if (!cancelled) setError(extractApiErrorMessage(err, dict.news.errorGeneric));
      });
    return () => {
      cancelled = true;
    };
  }, [selectedCategory, search, dict.news.errorGeneric]);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-[var(--foreground)]">
          {dict.news.title}
        </h1>
        <p className="text-sm text-[var(--muted-foreground)]">{dict.news.subtitle}</p>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-1.5" role="tablist">
          <Button
            type="button"
            role="tab"
            aria-selected={selectedCategory === ""}
            size="sm"
            variant={selectedCategory === "" ? "default" : "outline"}
            onClick={() => setSelectedCategory("")}
          >
            {dict.news.allCategories}
          </Button>
          {CATEGORIES.map((cat) => (
            <Button
              key={cat}
              type="button"
              role="tab"
              aria-selected={selectedCategory === cat}
              size="sm"
              variant={selectedCategory === cat ? "default" : "outline"}
              onClick={() => setSelectedCategory(cat)}
            >
              {cat}
            </Button>
          ))}
        </div>

        <Input
          aria-label={dict.news.searchPlaceholder}
          placeholder={dict.news.searchPlaceholder}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full sm:w-64"
        />
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
        >
          {error}
        </div>
      )}

      {articles.length === 0 ? (
        <Card>
          <CardContent className="py-8 text-center text-sm text-[var(--muted-foreground)]">
            {dict.news.empty}
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {articles.map((article) => (
            <Card key={article.id} className="flex flex-col justify-between">
              <CardHeader className="space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-[var(--muted-foreground)]">
                  <div className="flex items-center gap-1.5">
                    <Badge variant="outline">{article.source_name}</Badge>
                    <Badge variant="outline">{article.category}</Badge>
                  </div>
                  <time
                    dateTime={article.published_at}
                    className="font-mono-num"
                  >
                    {new Date(article.published_at).toLocaleString(locale)}
                  </time>
                </div>
                <CardTitle className="text-base leading-snug">
                  <a
                    href={article.original_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="hover:text-[var(--primary)] transition-colors"
                  >
                    {article.title}
                  </a>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {article.summary && (
                  <p className="text-xs text-[var(--muted-foreground)] leading-relaxed">
                    {article.summary}
                  </p>
                )}

                {article.related_instruments.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {article.related_instruments.map((inst) => (
                      <Link
                        key={inst.id}
                        href={`/${locale}/instruments/${inst.slug}`}
                        className="inline-flex items-center rounded-[4px] border border-[var(--border)] px-2 py-0.5 text-[11px] font-medium hover:border-[var(--primary)]"
                      >
                        {inst.name}
                      </Link>
                    ))}
                  </div>
                )}

                <div className="pt-2 border-t border-[var(--border)] flex items-center justify-between text-xs">
                  <a
                    href={article.source_website}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-[var(--muted-foreground)] hover:underline"
                  >
                    {article.source_name} · {article.license_type}
                  </a>
                  <a
                    href={article.original_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 font-medium text-[var(--primary)] hover:underline"
                  >
                    {dict.news.readOriginal}
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
