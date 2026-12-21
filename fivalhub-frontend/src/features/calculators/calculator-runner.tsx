"use client";

import * as React from "react";
import Link from "next/link";
import type * as echarts from "echarts";
import { Bookmark, Plus, RotateCcw, Trash2 } from "lucide-react";
import { EChartsBox } from "@/components/charts/echarts-box";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/features/auth/auth-provider";
import type {
  CalculatorDefinition,
  CalculatorFieldDef,
  KpiFormat,
} from "@/features/calculators/types";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { formatCurrency, formatDecimal } from "@/lib/formatters";
import { cn } from "@/lib/utils";
import {
  deleteSavedCalculation,
  listSavedCalculations,
  runCalculatorBySlug,
  saveCalculation,
  type SavedCalculation,
} from "@/services/calculators";

type FieldValue = string | boolean | Array<Record<string, string>>;
type FormState = Record<string, FieldValue>;

const MAX_TABLE_ROWS = 36;

const TEXT_ENUM_LABELS: Record<string, Record<Locale, string>> = {
  BUY: { es: "Comprar", en: "Buy" },
  SELL: { es: "Vender", en: "Sell" },
  HOLD: { es: "Mantener", en: "Hold" },
  RENT: { es: "Alquilar", en: "Rent" },
  A: { es: "Oferta A", en: "Offer A" },
  B: { es: "Oferta B", en: "Offer B" },
  POSITIVE_EDGE: { es: "Ventaja positiva", en: "Positive edge" },
  OVER_LEVERAGED: { es: "Sobreapalancado", en: "Over-leveraged" },
  NEGATIVE_EDGE: { es: "Ventaja negativa", en: "Negative edge" },
};

function buildInitialState(fields: CalculatorFieldDef[]): FormState {
  const state: FormState = {};
  for (const field of fields) {
    if (Array.isArray(field.defaultValue)) {
      state[field.name] = field.defaultValue.map((row) => ({ ...row }));
    } else {
      state[field.name] = field.defaultValue;
    }
  }
  return state;
}

function buildPayload(fields: CalculatorFieldDef[], formState: FormState): Record<string, unknown> {
  const payload: Record<string, unknown> = {};
  for (const field of fields) {
    const raw = formState[field.name];
    if (field.type === "integer") {
      const str = String(raw ?? "").trim();
      if (field.optional && str === "") continue;
      payload[field.name] = Number(str);
    } else if (field.type === "decimal") {
      const str = String(raw ?? "").trim();
      if (field.optional && str === "") continue;
      payload[field.name] = str;
    } else if (field.type === "boolean") {
      payload[field.name] = Boolean(raw);
    } else if (field.type === "select") {
      const str = String(raw ?? "");
      payload[field.name] = /^\d+$/.test(str) ? Number(str) : str;
    } else if (field.type === "csv_decimals") {
      payload[field.name] = String(raw ?? "")
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean);
    } else if (field.type === "list_objects") {
      payload[field.name] = Array.isArray(raw) ? raw : [];
    }
  }
  return payload;
}

function formatResultValue(
  value: unknown,
  format: KpiFormat,
  currency: string,
  locale: Locale,
  dict: Dictionary,
): string {
  if (value === null || value === undefined || value === "") {
    return dict.home.notAvailable;
  }
  switch (format) {
    case "currency":
      return formatCurrency(String(value), currency, locale);
    case "percent":
      return `${formatDecimal(String(value), locale, 2)}%`;
    case "decimal":
      return formatDecimal(String(value), locale, 4);
    case "integer":
      return formatDecimal(String(value), locale, 0);
    case "boolean":
      return Boolean(value) ? dict.calculators.yesLabel : dict.calculators.noLabel;
    case "years":
      return `${formatDecimal(String(value), locale, 2)} ${dict.calculators.yearsUnit}`;
    case "months":
      return `${formatDecimal(String(value), locale, 1)} ${dict.calculators.monthsUnit}`;
    case "text": {
      const text = String(value);
      const mapped = TEXT_ENUM_LABELS[text];
      return mapped ? mapped[locale] : text;
    }
  }
}

interface CalculatorRunnerProps {
  calc: CalculatorDefinition;
  locale: Locale;
  dict: Dictionary;
  autoCalculate?: boolean;
}

export function CalculatorRunner({
  calc,
  locale,
  dict,
  autoCalculate = false,
}: CalculatorRunnerProps) {
  const { user, baseCurrency, themeMode } = useAuth();
  const [formState, setFormState] = React.useState<FormState>(() => buildInitialState(calc.fields));
  const [result, setResult] = React.useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const [saveTitle, setSaveTitle] = React.useState("");
  const [saving, setSaving] = React.useState(false);
  const [saveNotice, setSaveNotice] = React.useState<string | null>(null);
  const [savedItems, setSavedItems] = React.useState<SavedCalculation[]>([]);

  const isDark = themeMode === "dark";

  React.useEffect(() => {
    setFormState(buildInitialState(calc.fields));
    setResult(null);
    setError(null);
    setSaveNotice(null);
  }, [calc.slug, calc.fields]);

  React.useEffect(() => {
    if (!autoCalculate) return;
    let cancelled = false;
    const initialPayload = buildPayload(calc.fields, buildInitialState(calc.fields));
    setLoading(true);
    runCalculatorBySlug(calc.slug, initialPayload)
      .then((res) => {
        if (!cancelled) setResult(res);
      })
      .catch(() => {
        // Silent fallback on initial auto-run; manual submit surfaces exact errors.
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [autoCalculate, calc.slug, calc.fields]);

  React.useEffect(() => {
    if (!user) {
      setSavedItems([]);
      return;
    }
    let cancelled = false;
    listSavedCalculations(calc.slug)
      .then((items) => {
        if (!cancelled) setSavedItems(items);
      })
      .catch(() => {
        if (!cancelled) setSavedItems([]);
      });
    return () => {
      cancelled = true;
    };
  }, [user, calc.slug]);

  const handleFieldChange = (name: string, value: FieldValue) => {
    setFormState((prev) => ({ ...prev, [name]: value }));
  };

  const handleListCellChange = (
    fieldName: string,
    rowIdx: number,
    subField: string,
    value: string,
  ) => {
    setFormState((prev) => {
      const rows = Array.isArray(prev[fieldName])
        ? [...(prev[fieldName] as Array<Record<string, string>>)]
        : [];
      rows[rowIdx] = { ...(rows[rowIdx] ?? {}), [subField]: value };
      return { ...prev, [fieldName]: rows };
    });
  };

  const handleAddListRow = (field: CalculatorFieldDef) => {
    const newRow: Record<string, string> = {};
    for (const sub of field.listFields ?? []) {
      newRow[sub.name] = sub.defaultValue;
    }
    setFormState((prev) => {
      const rows = Array.isArray(prev[field.name])
        ? [...(prev[field.name] as Array<Record<string, string>>)]
        : [];
      return { ...prev, [field.name]: [...rows, newRow] };
    });
  };

  const handleRemoveListRow = (fieldName: string, rowIdx: number) => {
    setFormState((prev) => {
      const rows = Array.isArray(prev[fieldName])
        ? [...(prev[fieldName] as Array<Record<string, string>>)]
        : [];
      if (rows.length <= 1) return prev;
      rows.splice(rowIdx, 1);
      return { ...prev, [fieldName]: rows };
    });
  };

  const handleReset = () => {
    setFormState(buildInitialState(calc.fields));
    setError(null);
    setSaveNotice(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSaveNotice(null);
    setLoading(true);
    try {
      const payload = buildPayload(calc.fields, formState);
      const data = await runCalculatorBySlug(calc.slug, payload);
      setResult(data);
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.calculators.error));
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!user) return;
    setError(null);
    setSaveNotice(null);
    setSaving(true);
    try {
      const payload = buildPayload(calc.fields, formState);
      const created = await saveCalculation({
        calculator_type: calc.slug,
        title: saveTitle.trim() || calc.title[locale],
        input_parameters: payload,
      });
      setSavedItems((prev) => [created, ...prev]);
      setSaveTitle("");
      setSaveNotice(dict.calculators.savedSuccess);
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.calculators.error));
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteSaved = async (id: string) => {
    try {
      await deleteSavedCalculation(id);
      setSavedItems((prev) => prev.filter((item) => item.id !== id));
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.calculators.error));
    }
  };

  const chartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!calc.chart || !result) return null;
    const rawArray = result[calc.chart.arrayKey];
    if (!Array.isArray(rawArray) || rawArray.length === 0) return null;
    const rows = rawArray as Array<Record<string, unknown>>;

    const textColor = isDark ? "#94a3b8" : "#475569";
    const gridBorder = isDark ? "#1e293b" : "#e2e8f0";
    const prefix = calc.chart.xLabelPrefix?.[locale] ?? "";

    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      legend: { textStyle: { color: textColor, fontSize: 11 } },
      grid: { left: 64, right: 16, top: 32, bottom: 26 },
      xAxis: {
        type: "category",
        data: rows.map((row) => `${prefix}${String(row[calc.chart!.xKey] ?? "")}`),
        axisLabel: { color: textColor, fontSize: 11 },
      },
      yAxis: {
        type: "value",
        splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
        axisLabel: { color: textColor, fontSize: 11 },
      },
      series: calc.chart.series.map((seriesDef) => ({
        name: seriesDef.label[locale],
        type: "line",
        smooth: false,
        showSymbol: rows.length <= 20,
        data: rows.map((row) => Number(row[seriesDef.key] ?? 0)),
        lineStyle: { color: seriesDef.color, width: 2 },
        itemStyle: { color: seriesDef.color },
        areaStyle: seriesDef.area ? { color: seriesDef.color, opacity: 0.12 } : undefined,
      })),
    };
  }, [calc.chart, result, isDark, locale]);

  const tableRows = React.useMemo<Array<Record<string, unknown>>>(() => {
    if (!calc.table || !result) return [];
    const rawArray = result[calc.table.arrayKey];
    if (!Array.isArray(rawArray)) return [];
    return rawArray as Array<Record<string, unknown>>;
  }, [calc.table, result]);

  const minRows = calc.slug === "portfolio-rebalance" ? 2 : 1;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* Input Form */}
        <Card className="lg:col-span-5">
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <CardTitle>{dict.calculators.inputsTitle}</CardTitle>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={handleReset}
              className="h-7 px-2 text-xs text-[var(--muted-foreground)]"
            >
              <RotateCcw className="h-3 w-3" />
              {dict.calculators.resetDefaults}
            </Button>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              {calc.fields.map((field) => {
                const inputId = `calc-field-${calc.slug}-${field.name}`;

                if (field.type === "boolean") {
                  return (
                    <div
                      key={field.name}
                      className="flex items-center justify-between gap-3 rounded-[6px] border border-[var(--border)] px-3 py-2.5"
                    >
                      <Label htmlFor={inputId} className="text-xs font-medium cursor-pointer">
                        {field.label[locale]}
                      </Label>
                      <input
                        id={inputId}
                        type="checkbox"
                        checked={Boolean(formState[field.name])}
                        onChange={(e) => handleFieldChange(field.name, e.target.checked)}
                        className="h-4 w-4 accent-[var(--primary)] cursor-pointer"
                      />
                    </div>
                  );
                }

                if (field.type === "select" && field.options) {
                  return (
                    <div key={field.name} className="space-y-1.5">
                      <Label htmlFor={inputId} className="text-xs font-medium">
                        {field.label[locale]}
                      </Label>
                      <select
                        id={inputId}
                        value={String(formState[field.name] ?? "")}
                        onChange={(e) => handleFieldChange(field.name, e.target.value)}
                        className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--background)] px-3 py-1 text-sm text-[var(--foreground)] focus:border-[var(--primary)] focus:outline-none"
                      >
                        {field.options.map((opt) => (
                          <option key={opt.value} value={opt.value}>
                            {opt.label[locale]}
                          </option>
                        ))}
                      </select>
                    </div>
                  );
                }

                if (field.type === "list_objects" && field.listFields) {
                  const rows = Array.isArray(formState[field.name])
                    ? (formState[field.name] as Array<Record<string, string>>)
                    : [];
                  return (
                    <div key={field.name} className="space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <Label className="text-xs font-medium">{field.label[locale]}</Label>
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          onClick={() => handleAddListRow(field)}
                          className="h-7 px-2 text-xs"
                        >
                          <Plus className="h-3 w-3" />
                          {dict.calculators.addRow}
                        </Button>
                      </div>

                      <div className="space-y-2">
                        {rows.map((row, rowIdx) => (
                          <div
                            key={`${field.name}-${rowIdx}`}
                            className="rounded-[6px] border border-[var(--border)] bg-[var(--background)] p-2.5 space-y-2"
                          >
                            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                              {field.listFields!.map((sub) => (
                                <div key={sub.name} className="space-y-1">
                                  <label
                                    htmlFor={`${inputId}-${rowIdx}-${sub.name}`}
                                    className="block text-[11px] text-[var(--muted-foreground)]"
                                  >
                                    {sub.label[locale]}
                                  </label>
                                  <Input
                                    id={`${inputId}-${rowIdx}-${sub.name}`}
                                    type={sub.type === "decimal" ? "text" : "text"}
                                    inputMode={sub.type === "decimal" ? "decimal" : "text"}
                                    value={row[sub.name] ?? ""}
                                    onChange={(e) =>
                                      handleListCellChange(
                                        field.name,
                                        rowIdx,
                                        sub.name,
                                        e.target.value,
                                      )
                                    }
                                    className={cn(
                                      "h-8 text-xs",
                                      sub.type === "decimal" && "font-mono-num",
                                    )}
                                  />
                                </div>
                              ))}
                            </div>
                            {rows.length > minRows && (
                              <div className="flex justify-end">
                                <button
                                  type="button"
                                  onClick={() => handleRemoveListRow(field.name, rowIdx)}
                                  className="inline-flex items-center gap-1 text-[11px] text-[var(--muted-foreground)] hover:text-red-600 cursor-pointer"
                                >
                                  <Trash2 className="h-3 w-3" />
                                  {dict.calculators.removeRow}
                                </button>
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  );
                }

                return (
                  <div key={field.name} className="space-y-1.5">
                    <Label htmlFor={inputId} className="text-xs font-medium">
                      {field.label[locale]}
                    </Label>
                    <Input
                      id={inputId}
                      type={field.type === "integer" ? "number" : "text"}
                      inputMode={
                        field.type === "integer"
                          ? "numeric"
                          : field.type === "decimal"
                            ? "decimal"
                            : "text"
                      }
                      value={String(formState[field.name] ?? "")}
                      onChange={(e) => handleFieldChange(field.name, e.target.value)}
                      required={!field.optional}
                      className={cn(
                        (field.type === "decimal" || field.type === "integer") && "font-mono-num",
                      )}
                    />
                    {field.helper && (
                      <p className="text-[11px] text-[var(--muted-foreground)]">
                        {field.helper[locale]}
                      </p>
                    )}
                  </div>
                );
              })}

              {error && (
                <div
                  role="alert"
                  className="rounded-[6px] border border-red-500/30 bg-red-500/10 px-3 py-2 text-xs text-red-600 dark:text-red-400"
                >
                  {error}
                </div>
              )}

              <Button type="submit" disabled={loading} className="w-full">
                {loading ? dict.calculators.calculating : dict.calculators.calculate}
              </Button>
            </form>
          </CardContent>
        </Card>

        {/* Results Panel */}
        <div className="lg:col-span-7 space-y-5">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between gap-2">
              <CardTitle>{dict.calculators.resultsTitle}</CardTitle>
              <Badge variant="outline" className="font-mono-num">
                {baseCurrency}
              </Badge>
            </CardHeader>
            <CardContent className="space-y-5">
              {!result ? (
                <div className="rounded-[6px] border border-dashed border-[var(--border)] bg-[var(--background)] px-4 py-10 text-center text-sm text-[var(--muted-foreground)]">
                  {loading ? dict.calculators.calculating : dict.calculators.resultEmptyHint}
                </div>
              ) : (
                <>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {calc.kpis.map((kpi) => {
                      const rawValue = result[kpi.key];
                      const formatted = formatResultValue(
                        rawValue,
                        kpi.format,
                        baseCurrency,
                        locale,
                        dict,
                      );
                      return (
                        <div
                          key={kpi.key}
                          className={cn(
                            "rounded-[6px] border p-3.5",
                            kpi.highlight
                              ? "border-[var(--primary)]/40 bg-[var(--primary)]/[0.05]"
                              : "border-[var(--border)] bg-[var(--background)]",
                          )}
                        >
                          <p className="text-xs text-[var(--muted-foreground)]">
                            {kpi.label[locale]}
                          </p>
                          <p
                            className={cn(
                              "mt-1 font-mono-num font-bold tracking-tight",
                              kpi.highlight
                                ? "text-xl text-[var(--primary)]"
                                : "text-lg text-[var(--foreground)]",
                            )}
                          >
                            {formatted}
                          </p>
                        </div>
                      );
                    })}
                  </div>

                  {chartOption && (
                    <div className="space-y-2 border-t border-[var(--border)] pt-4">
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
                        {dict.calculators.chartTitle}
                      </h3>
                      <EChartsBox option={chartOption} height={280} />
                    </div>
                  )}
                </>
              )}
            </CardContent>
          </Card>

          {/* Save Calculation Card */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between gap-2 pb-3">
              <div className="flex items-center gap-2">
                <Bookmark className="h-4 w-4 text-[var(--primary)]" />
                <CardTitle className="text-sm">{dict.calculators.savedTitle}</CardTitle>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {!user ? (
                <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-[var(--muted-foreground)]">
                  <span>{dict.calculators.loginToSave}</span>
                  <Button asChild size="sm" variant="outline">
                    <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
                  </Button>
                </div>
              ) : (
                <>
                  <div className="flex flex-col sm:flex-row gap-2">
                    <Input
                      type="text"
                      value={saveTitle}
                      onChange={(e) => setSaveTitle(e.target.value)}
                      placeholder={dict.calculators.savePlaceholder}
                      className="h-9 text-xs"
                    />
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      disabled={saving}
                      onClick={handleSave}
                      className="shrink-0 h-9"
                    >
                      {saving ? dict.calculators.saving : dict.calculators.saveButton}
                    </Button>
                  </div>

                  {saveNotice && (
                    <p role="status" className="text-xs text-[var(--primary)] font-medium">
                      {saveNotice}
                    </p>
                  )}

                  {savedItems.length > 0 && (
                    <ul className="divide-y divide-[var(--border)] border-t border-[var(--border)] pt-2">
                      {savedItems.map((item) => (
                        <li
                          key={item.id}
                          className="flex items-center justify-between gap-2 py-1.5 text-xs"
                        >
                          <div className="min-w-0">
                            <span className="font-medium text-[var(--foreground)]">
                              {item.title}
                            </span>
                            <span className="ml-2 font-mono-num text-[var(--muted-foreground)]">
                              {item.created_at.slice(0, 10)}
                            </span>
                          </div>
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            onClick={() => handleDeleteSaved(item.id)}
                            aria-label={dict.calculators.deleteSaved}
                            className="h-7 px-2"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </Button>
                        </li>
                      ))}
                    </ul>
                  )}
                </>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Semantic HTML Schedule / Breakdown Table */}
      {calc.table && tableRows.length > 0 && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <CardTitle>{calc.table.title[locale]}</CardTitle>
            {tableRows.length > MAX_TABLE_ROWS && (
              <span className="text-xs text-[var(--muted-foreground)]">
                {dict.calculators.showingRowsNote}
              </span>
            )}
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[var(--border)] text-[var(--muted-foreground)]">
                    {calc.table.columns.map((col) => (
                      <th
                        key={col.key}
                        className={cn(
                          "py-2 px-2 font-medium",
                          col.format === "text" ? "text-left" : "text-right",
                        )}
                      >
                        {col.label[locale]}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border)]">
                  {tableRows.slice(0, MAX_TABLE_ROWS).map((row, idx) => (
                    <tr key={idx} className="hover:bg-[var(--surface-muted)]/40">
                      {calc.table!.columns.map((col) => (
                        <td
                          key={col.key}
                          className={cn(
                            "py-2 px-2",
                            col.format === "text"
                              ? "text-left font-medium"
                              : "text-right font-mono-num",
                          )}
                        >
                          {formatResultValue(
                            row[col.key],
                            col.format,
                            baseCurrency,
                            locale,
                            dict,
                          )}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
