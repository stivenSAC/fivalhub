import type { CalculatorTypeEnum } from "@/services/calculators";
import { INVESTING_AND_CREDIT_CALCULATORS } from "./catalog-investing-credit";
import { REAL_ESTATE_AND_PERSONAL_CALCULATORS } from "./catalog-realestate-personal";
import { TRADING_AND_BUSINESS_CALCULATORS } from "./catalog-trading-business";
import type { CalculatorCategory, CalculatorDefinition } from "./types";

export { CALCULATOR_CATEGORIES } from "./types";
export type {
  CalculatorCategory,
  CalculatorDefinition,
  CalculatorFieldDef,
  CalculatorKpiDef,
} from "./types";

export const ALL_CALCULATORS: CalculatorDefinition[] = [
  ...INVESTING_AND_CREDIT_CALCULATORS,
  ...REAL_ESTATE_AND_PERSONAL_CALCULATORS,
  ...TRADING_AND_BUSINESS_CALCULATORS,
];

export const CALCULATORS_BY_SLUG: Record<string, CalculatorDefinition> = Object.fromEntries(
  ALL_CALCULATORS.map((calc) => [calc.slug, calc]),
);

export const CALCULATOR_SLUGS: CalculatorTypeEnum[] = ALL_CALCULATORS.map((calc) => calc.slug);

export function getCalculatorBySlug(slug: string): CalculatorDefinition | undefined {
  return CALCULATORS_BY_SLUG[slug];
}

export function getCalculatorsByCategory(category: CalculatorCategory): CalculatorDefinition[] {
  return ALL_CALCULATORS.filter((calc) => calc.category === category);
}

export function getRelatedCalculators(calc: CalculatorDefinition): CalculatorDefinition[] {
  return calc.relatedSlugs
    .map((slug) => CALCULATORS_BY_SLUG[slug])
    .filter((item): item is CalculatorDefinition => Boolean(item));
}
