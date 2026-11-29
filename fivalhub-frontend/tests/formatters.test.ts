import { describe, expect, it } from "vitest";
import { formatCurrency, formatDecimal } from "@/lib/formatters";

describe("formatters", () => {
  it("formats currency in en-US and es-ES locales", () => {
    const en = formatCurrency("1234.56", "USD", "en");
    const es = formatCurrency("1234.56", "EUR", "es");

    expect(en).toContain("1,234.56");
    expect(es).toContain("1234,56".slice(-3)); // decimal comma in es-ES
  });

  it("formats decimals preserving precision without NaN", () => {
    expect(formatDecimal("0.0001", "en", 4)).toBe("0.0001");
    expect(formatDecimal("not-a-number", "en")).toBe("not-a-number");
  });
});
