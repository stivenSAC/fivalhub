import type { Locale } from "@/i18n/config";
import type { CalculatorTypeEnum } from "@/services/calculators";

export type CalculatorCategory =
  | "investing"
  | "credit"
  | "real-estate"
  | "personal-finance"
  | "trading"
  | "business";

export type LocalizedText = Record<Locale, string>;

export interface SelectOption {
  value: string;
  label: LocalizedText;
}

export interface ListSubField {
  name: string;
  label: LocalizedText;
  type: "text" | "decimal";
  defaultValue: string;
}

export interface CalculatorFieldDef {
  name: string;
  label: LocalizedText;
  type: "decimal" | "integer" | "boolean" | "select" | "csv_decimals" | "list_objects";
  defaultValue: string | boolean | Array<Record<string, string>>;
  required?: boolean;
  optional?: boolean;
  step?: string;
  min?: string;
  max?: string;
  options?: SelectOption[];
  listFields?: ListSubField[];
  helper?: LocalizedText;
}

export type KpiFormat =
  | "currency"
  | "percent"
  | "decimal"
  | "integer"
  | "boolean"
  | "text"
  | "years"
  | "months";

export interface CalculatorKpiDef {
  key: string;
  label: LocalizedText;
  format: KpiFormat;
  highlight?: boolean;
}

export interface CalculatorChartSeriesDef {
  key: string;
  label: LocalizedText;
  color: string;
  area?: boolean;
}

export interface CalculatorChartDef {
  arrayKey: string;
  xKey: string;
  xLabelPrefix?: LocalizedText;
  series: CalculatorChartSeriesDef[];
}

export interface CalculatorTableColDef {
  key: string;
  label: LocalizedText;
  format: KpiFormat;
}

export interface CalculatorTableDef {
  arrayKey: string;
  title: LocalizedText;
  columns: CalculatorTableColDef[];
}

export interface CalculatorFaqItem {
  question: LocalizedText;
  answer: LocalizedText;
}

export interface CalculatorDefinition {
  slug: CalculatorTypeEnum;
  category: CalculatorCategory;
  title: LocalizedText;
  shortDescription: LocalizedText;
  seoTitle: LocalizedText;
  seoDescription: LocalizedText;
  answerSummary: LocalizedText;
  formula: string;
  formulaNote: LocalizedText;
  exampleText: LocalizedText;
  keywords: string;
  fields: CalculatorFieldDef[];
  kpis: CalculatorKpiDef[];
  chart?: CalculatorChartDef;
  table?: CalculatorTableDef;
  faqs: CalculatorFaqItem[];
  relatedSlugs: CalculatorTypeEnum[];
}

export const CALCULATOR_CATEGORIES: Array<{
  id: CalculatorCategory;
  label: LocalizedText;
  description: LocalizedText;
}> = [
  {
    id: "investing",
    label: { es: "Inversión y Patrimonio", en: "Investing & Wealth" },
    description: {
      es: "Interés compuesto, ROI/CAGR, dividendos, DCA, CDT, Regla del 72 y rebalanceo.",
      en: "Compound interest, ROI/CAGR, dividends, DCA, CDs, Rule of 72, and rebalancing.",
    },
  },
  {
    id: "credit",
    label: { es: "Crédito, Tasas y Deudas", en: "Credit, Rates & Debt" },
    description: {
      es: "Préstamos, tarjetas de crédito, Avalancha vs. Bola de Nieve, crédito vehicular y tasas EA/APR.",
      en: "Loans, credit cards, Avalanche vs. Snowball, auto loans, and EAR/APR rate conversion.",
    },
  },
  {
    id: "real-estate",
    label: { es: "Bienes Raíces e Hipotecas", en: "Real Estate & Mortgages" },
    description: {
      es: "Hipotecas, Cap Rate, Cash-on-Cash, comprar vs. alquilar y refinanciación.",
      en: "Mortgages, rental yield, Cap Rate, rent vs. buy, and mortgage refinancing.",
    },
  },
  {
    id: "personal-finance",
    label: { es: "Finanzas Personales y FIRE", en: "Personal Finance & FIRE" },
    description: {
      es: "Retiro, Número FIRE, presupuesto 50/30/20, fondo de emergencia, metas, inflación y patrimonio neto.",
      en: "Retirement, FIRE number, 50/30/20 budget, emergency fund, goals, inflation, and net worth.",
    },
  },
  {
    id: "trading",
    label: { es: "Trading, Cripto y Divisas", en: "Trading, Crypto & FX" },
    description: {
      es: "Tamaño de posición, ganancias cripto, precio promedio, criterio de Kelly y conversión FX.",
      en: "Position sizing, crypto profit & fees, stock average cost, Kelly criterion, and FX spread.",
    },
  },
  {
    id: "business",
    label: { es: "Negocios, Salarios e Impuestos", en: "Business, Salary & Taxes" },
    description: {
      es: "Punto de equilibrio, margen y markup, IVA/Sales Tax, ganancias de capital y conversor salarial.",
      en: "Break-even, profit margin & markup, VAT/sales tax, capital gains tax, and salary converter.",
    },
  },
];
