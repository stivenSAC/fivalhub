import Link from "next/link";
import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import type { Locale } from "@/i18n/config";
import { formatCurrency, formatDecimal } from "@/lib/formatters";
import type { FXRate, OverviewInstrument } from "@/services/markets";
import { cn } from "@/lib/utils";

interface TickerBarProps {
  locale: Locale;
  instruments: OverviewInstrument[];
  fxRates: FXRate[];
}

export function TickerBar({ locale, instruments, fxRates }: TickerBarProps) {
  if (instruments.length === 0 && fxRates.length === 0) {
    return null;
  }

  return (
    <div className="rounded-[8px] border border-[var(--border)] bg-[var(--surface)] px-3 py-2 overflow-x-auto">
      <div className="flex items-center gap-5 min-w-max text-xs">
        {instruments.slice(0, 6).map((item) => {
          const quote = item.latest_quote;
          const pct = quote?.change_percent ? Number(quote.change_percent) : null;
          const bullish = pct !== null ? pct >= 0 : null;

          return (
            <Link
              key={item.id}
              href={`/${locale}/instruments/${item.slug}`}
              className="inline-flex items-center gap-2 hover:text-[var(--primary)] transition-colors"
            >
              <span className="font-mono-num font-semibold text-[var(--foreground)]">
                {item.ticker ?? item.name}
              </span>
              <span className="font-mono-num text-[var(--muted-foreground)]">
                {quote ? formatCurrency(quote.price, quote.currency, locale) : "—"}
              </span>
              {pct !== null && (
                <span
                  className={cn(
                    "inline-flex items-center gap-0.5 font-mono-num font-medium",
                    bullish ? "text-[var(--bullish)]" : "text-[var(--bearish)]",
                  )}
                >
                  {bullish ? (
                    <ArrowUpRight className="h-3 w-3" />
                  ) : (
                    <ArrowDownRight className="h-3 w-3" />
                  )}
                  {bullish ? "+" : ""}
                  {pct.toFixed(2)}%
                </span>
              )}
            </Link>
          );
        })}

        {fxRates.slice(0, 4).map((fx) => {
          const fxSlug = `${fx.base_currency.toLowerCase()}-${fx.quote_currency.toLowerCase()}`;
          return (
            <Link
              key={fx.id}
              href={`/${locale}/instruments/${fxSlug}`}
              className="inline-flex items-center gap-1.5 border-l border-[var(--border)] pl-4 hover:text-[var(--primary)] transition-colors"
            >
              <span className="font-mono-num font-semibold text-[var(--secondary-brand)]">
                {fx.base_currency}/{fx.quote_currency}
              </span>
              <span className="font-mono-num text-[var(--foreground)]">
                {formatDecimal(fx.rate, locale, 4)}
              </span>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
