export function formatCurrency(
  amount: string | number,
  currency: string = "USD",
  locale: string = "es",
): string {
  const numeric = typeof amount === "string" ? Number(amount) : amount;
  if (Number.isNaN(numeric)) return String(amount);

  return new Intl.NumberFormat(locale === "en" ? "en-US" : "es-ES", {
    style: "currency",
    currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(numeric);
}

export function formatDecimal(
  value: string | number,
  locale: string = "es",
  maximumFractionDigits: number = 4,
): string {
  const numeric = typeof value === "string" ? Number(value) : value;
  if (Number.isNaN(numeric)) return String(value);

  return new Intl.NumberFormat(locale === "en" ? "en-US" : "es-ES", {
    maximumFractionDigits,
  }).format(numeric);
}
