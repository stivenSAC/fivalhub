"use client";

import * as React from "react";
import Link from "next/link";
import type * as echarts from "echarts";
import { EChartsBox } from "@/components/charts/echarts-box";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import { formatCurrency, formatDecimal } from "@/lib/formatters";
import {
  createBudget,
  createFinanceAccount,
  createFinanceTransaction,
  createSavingsGoal,
  deleteBudget,
  deleteFinanceAccount,
  deleteFinanceTransaction,
  deleteSavingsGoal,
  getFinanceSummary,
  listBudgets,
  listFinanceAccounts,
  listFinanceCategories,
  listFinanceTransactions,
  listSavingsGoals,
  type AccountType,
  type Budget,
  type FinanceCategory,
  type FinanceSummary,
  type FinancialAccount,
  type PersonalTransaction,
  type PersonalTransactionType,
  type SavingsGoal,
} from "@/services/finance";

interface PersonalFinanceWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
}

export function PersonalFinanceWorkspace({ locale, dict }: PersonalFinanceWorkspaceProps) {
  const { user, isLoading: authLoading, baseCurrency, themeMode } = useAuth();
  const [summary, setSummary] = React.useState<FinanceSummary | null>(null);
  const [accounts, setAccounts] = React.useState<FinancialAccount[]>([]);
  const [categories, setCategories] = React.useState<FinanceCategory[]>([]);
  const [transactions, setTransactions] = React.useState<PersonalTransaction[]>([]);
  const [budgets, setBudgets] = React.useState<Budget[]>([]);
  const [goals, setGoals] = React.useState<SavingsGoal[]>([]);
  const [error, setError] = React.useState<string | null>(null);

  // Account form
  const [accName, setAccName] = React.useState("");
  const [accType, setAccType] = React.useState<AccountType>("BANK");
  const [accBalance, setAccBalance] = React.useState("0");

  // Unified transaction form
  const [txType, setTxType] = React.useState<PersonalTransactionType>("EXPENSE");
  const [txAccountId, setTxAccountId] = React.useState("");
  const [txDestAccountId, setTxDestAccountId] = React.useState("");
  const [txCategoryId, setTxCategoryId] = React.useState("");
  const [txAmount, setTxAmount] = React.useState("50");
  const [txDesc, setTxDesc] = React.useState("");

  // Budget form
  const [budgetCatId, setBudgetCatId] = React.useState("");
  const [budgetAmount, setBudgetAmount] = React.useState("500");

  // Goal form
  const [goalName, setGoalName] = React.useState("");
  const [goalTarget, setGoalTarget] = React.useState("5000");

  const isDark = themeMode === "dark";

  const refreshAll = React.useCallback(async () => {
    if (!user) return;
    try {
      const [sum, accs, cats, txs, bdgts, gls] = await Promise.all([
        getFinanceSummary(),
        listFinanceAccounts(),
        listFinanceCategories(),
        listFinanceTransactions(),
        listBudgets(),
        listSavingsGoals(),
      ]);
      setSummary(sum);
      setAccounts(accs);
      setCategories(cats);
      setTransactions(txs);
      setBudgets(bdgts);
      setGoals(gls);
      const firstAcc = accs[0];
      if (firstAcc && !txAccountId) {
        setTxAccountId(firstAcc.id);
      }
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.finance.errorGeneric));
    }
  }, [user, txAccountId, dict.finance.errorGeneric]);

  React.useEffect(() => {
    if (!user) return;
    void refreshAll();
  }, [user, refreshAll]);

  const handleAddAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!accName.trim()) return;
    setError(null);
    try {
      const created = await createFinanceAccount({
        name: accName.trim(),
        account_type: accType,
        currency: baseCurrency || "USD",
        initial_balance: accBalance || "0",
      });
      setAccName("");
      setAccBalance("0");
      if (!txAccountId) setTxAccountId(created.id);
      await refreshAll();
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.finance.errorGeneric));
    }
  };

  const handleAddTx = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!txAccountId) return;
    setError(null);
    try {
      await createFinanceTransaction({
        transaction_type: txType,
        account_id: txAccountId,
        destination_account_id: txType === "TRANSFER" ? txDestAccountId || null : null,
        category_id: txType === "TRANSFER" ? null : txCategoryId || null,
        amount: txAmount,
        description: txDesc.trim(),
      });
      setTxDesc("");
      await refreshAll();
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.finance.errorGeneric));
    }
  };

  const handleAddBudget = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!budgetCatId) return;
    setError(null);
    const today = new Date();
    const start = new Date(today.getFullYear(), today.getMonth(), 1).toISOString().slice(0, 10);
    const end = new Date(today.getFullYear(), today.getMonth() + 1, 0).toISOString().slice(0, 10);
    try {
      await createBudget({
        category_id: budgetCatId,
        amount: budgetAmount,
        currency: baseCurrency || "USD",
        period: "MONTHLY",
        start_date: start,
        end_date: end,
      });
      await refreshAll();
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.finance.errorGeneric));
    }
  };

  const handleAddGoal = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!goalName.trim()) return;
    setError(null);
    try {
      await createSavingsGoal({
        name: goalName.trim(),
        target_amount: goalTarget,
        current_amount: "0",
        currency: baseCurrency || "USD",
      });
      setGoalName("");
      await refreshAll();
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.finance.errorGeneric));
    }
  };

  const cashFlowChartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!summary) return null;
    const textColor = isDark ? "#94a3b8" : "#475569";
    const gridBorder = isDark ? "#1e293b" : "#e2e8f0";
    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      grid: { left: 56, right: 16, top: 20, bottom: 28 },
      xAxis: {
        type: "category",
        data: [dict.finance.kpiIncome, dict.finance.kpiExpense],
        axisLabel: { color: textColor, fontSize: 11 },
      },
      yAxis: {
        type: "value",
        splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
        axisLabel: { color: textColor, fontSize: 11 },
      },
      series: [
        {
          type: "bar",
          barWidth: 44,
          data: [
            { value: Number(summary.period_income), itemStyle: { color: "#15803d" } },
            { value: Number(summary.period_expense), itemStyle: { color: "#b91c1c" } },
          ],
        },
      ],
    };
  }, [summary, isDark, dict.finance.kpiIncome, dict.finance.kpiExpense]);

  const expenseChartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!summary || summary.expense_by_category.length === 0) return null;
    const textColor = isDark ? "#cbd5e1" : "#334155";
    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "item", formatter: "{b}: {c} ({d}%)" },
      legend: { bottom: 0, textStyle: { color: textColor, fontSize: 11 } },
      series: [
        {
          type: "pie",
          radius: ["48%", "74%"],
          center: ["50%", "44%"],
          label: { show: false },
          data: summary.expense_by_category.map((item) => ({
            name: locale === "es" ? item.name_es : item.name_en,
            value: Number(item.amount),
            itemStyle: { color: item.color || "#0f766e" },
          })),
        },
      ],
    };
  }, [summary, isDark, locale]);

  if (authLoading) {
    return (
      <div className="h-40 rounded-[8px] border border-[var(--border)] bg-[var(--surface)] animate-pulse" />
    );
  }

  if (!user) {
    return (
      <Card className="max-w-xl">
        <CardHeader>
          <CardTitle>{dict.finance.loginRequiredTitle}</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="text-sm text-[var(--muted-foreground)]">{dict.finance.loginRequiredBody}</p>
          <Button asChild>
            <Link href={`/${locale}/login`}>{dict.nav.login}</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  const displayCurrency = summary?.base_currency ?? baseCurrency;
  const filteredCategories = categories.filter((c) => c.category_type === txType);
  const expenseCategories = categories.filter((c) => c.category_type === "EXPENSE");

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-[var(--foreground)]">
          {dict.finance.title}
        </h1>
        <p className="text-sm text-[var(--muted-foreground)]">{dict.finance.subtitle}</p>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
        >
          {error}
        </div>
      )}

      {summary && (
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
          <KpiCard
            label={dict.finance.kpiNetWorth}
            value={formatCurrency(summary.net_worth, displayCurrency, locale)}
            highlight
          />
          <KpiCard
            label={dict.finance.kpiIncome}
            value={formatCurrency(summary.period_income, displayCurrency, locale)}
            tone="bullish"
          />
          <KpiCard
            label={dict.finance.kpiExpense}
            value={formatCurrency(summary.period_expense, displayCurrency, locale)}
            tone="bearish"
          />
          <KpiCard
            label={dict.finance.kpiCashFlow}
            value={formatCurrency(summary.net_cash_flow, displayCurrency, locale)}
            tone={Number(summary.net_cash_flow) >= 0 ? "bullish" : "bearish"}
          />
          <KpiCard
            label={dict.finance.kpiSavingsRate}
            value={`${formatDecimal(summary.savings_rate_percent, locale, 1)}%`}
          />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle>{dict.finance.cashFlowChartTitle}</CardTitle>
          </CardHeader>
          <CardContent>
            {cashFlowChartOption ? (
              <EChartsBox option={cashFlowChartOption} height={240} />
            ) : (
              <p className="text-xs text-[var(--muted-foreground)]">—</p>
            )}
          </CardContent>
        </Card>

        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle>{dict.finance.expenseChartTitle}</CardTitle>
          </CardHeader>
          <CardContent>
            {expenseChartOption ? (
              <EChartsBox option={expenseChartOption} height={240} />
            ) : (
              <p className="text-xs text-[var(--muted-foreground)]">—</p>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>{dict.finance.accountsTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handleAddAccount} className="space-y-2.5">
              <div className="space-y-1">
                <Label htmlFor="acc-name">{dict.finance.accountName}</Label>
                <Input
                  id="acc-name"
                  placeholder={dict.finance.accountNamePlaceholder}
                  value={accName}
                  onChange={(e) => setAccName(e.target.value)}
                />
              </div>
              <div className="grid grid-cols-2 gap-2.5">
                <div className="space-y-1">
                  <Label htmlFor="acc-type">{dict.finance.accountType}</Label>
                  <select
                    id="acc-type"
                    value={accType}
                    onChange={(e) => setAccType(e.target.value as AccountType)}
                    className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-sm"
                  >
                    <option value="BANK">BANK</option>
                    <option value="CASH">CASH</option>
                    <option value="CREDIT_CARD">CREDIT_CARD</option>
                    <option value="BROKER_CASH">BROKER_CASH</option>
                    <option value="LOAN">LOAN</option>
                  </select>
                </div>
                <div className="space-y-1">
                  <Label htmlFor="acc-bal">{dict.finance.initialBalance}</Label>
                  <Input
                    id="acc-bal"
                    value={accBalance}
                    onChange={(e) => setAccBalance(e.target.value)}
                  />
                </div>
              </div>
              <Button type="submit" size="sm" className="w-full">
                {dict.finance.addAccount}
              </Button>
            </form>

            {accounts.length === 0 ? (
              <p className="text-xs text-[var(--muted-foreground)]">{dict.finance.accountsEmpty}</p>
            ) : (
              <ul className="divide-y divide-[var(--border)]">
                {accounts.map((acc) => (
                  <li key={acc.id} className="py-2 flex items-center justify-between text-xs">
                    <div>
                      <p className="font-medium">{acc.name}</p>
                      <p className="text-[11px] text-[var(--muted-foreground)]">{acc.account_type}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono-num font-semibold">
                        {formatCurrency(acc.current_balance, acc.currency, locale)}
                      </span>
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        onClick={() => void deleteFinanceAccount(acc.id).then(refreshAll)}
                      >
                        {dict.finance.delete}
                      </Button>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>

        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle>{dict.finance.ledgerTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handleAddTx} className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div className="space-y-1">
                <Label htmlFor="pf-tx-type">{dict.finance.txType}</Label>
                <select
                  id="pf-tx-type"
                  value={txType}
                  onChange={(e) => setTxType(e.target.value as PersonalTransactionType)}
                  className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-sm"
                >
                  <option value="INCOME">INCOME</option>
                  <option value="EXPENSE">EXPENSE</option>
                  <option value="TRANSFER">TRANSFER</option>
                </select>
              </div>
              <div className="space-y-1">
                <Label htmlFor="pf-tx-amount">{dict.finance.amount}</Label>
                <Input
                  id="pf-tx-amount"
                  value={txAmount}
                  onChange={(e) => setTxAmount(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <Label htmlFor="pf-tx-acc">{dict.finance.sourceAccount}</Label>
                <select
                  id="pf-tx-acc"
                  value={txAccountId}
                  onChange={(e) => setTxAccountId(e.target.value)}
                  className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-sm"
                >
                  {accounts.map((acc) => (
                    <option key={acc.id} value={acc.id}>
                      {acc.name} ({acc.currency})
                    </option>
                  ))}
                </select>
              </div>
              {txType === "TRANSFER" ? (
                <div className="space-y-1">
                  <Label htmlFor="pf-tx-dest">{dict.finance.destAccount}</Label>
                  <select
                    id="pf-tx-dest"
                    value={txDestAccountId}
                    onChange={(e) => setTxDestAccountId(e.target.value)}
                    className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-sm"
                  >
                    <option value="">—</option>
                    {accounts
                      .filter((a) => a.id !== txAccountId)
                      .map((acc) => (
                        <option key={acc.id} value={acc.id}>
                          {acc.name} ({acc.currency})
                        </option>
                      ))}
                  </select>
                </div>
              ) : (
                <div className="space-y-1">
                  <Label htmlFor="pf-tx-cat">{dict.finance.category}</Label>
                  <select
                    id="pf-tx-cat"
                    value={txCategoryId}
                    onChange={(e) => setTxCategoryId(e.target.value)}
                    className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-sm"
                  >
                    <option value="">{dict.finance.noCategory}</option>
                    {filteredCategories.map((c) => (
                      <option key={c.id} value={c.id}>
                        {locale === "es" ? c.name_es : c.name_en}
                      </option>
                    ))}
                  </select>
                </div>
              )}
              <div className="sm:col-span-2 space-y-1">
                <Label htmlFor="pf-tx-desc">{dict.finance.description}</Label>
                <Input
                  id="pf-tx-desc"
                  value={txDesc}
                  onChange={(e) => setTxDesc(e.target.value)}
                />
              </div>
              <Button type="submit" size="sm" className="sm:col-span-2">
                {dict.finance.addTx}
              </Button>
            </form>

            <div className="pt-3 border-t border-[var(--border)]">
              <h3 className="text-xs font-semibold text-[var(--muted-foreground)] mb-2">
                {dict.finance.historyTitle}
              </h3>
              {transactions.length === 0 ? (
                <p className="text-xs text-[var(--muted-foreground)]">{dict.finance.historyEmpty}</p>
              ) : (
                <ul className="divide-y divide-[var(--border)]">
                  {transactions.slice(0, 10).map((tx) => (
                    <li key={tx.id} className="py-2 flex items-center justify-between text-xs gap-2">
                      <div>
                        <span className="font-semibold">{tx.transaction_type}</span> ·{" "}
                        <span>{tx.account_name}</span>
                        {tx.destination_account_name && ` → ${tx.destination_account_name}`}
                        {tx.description && (
                          <p className="text-[11px] text-[var(--muted-foreground)]">{tx.description}</p>
                        )}
                      </div>
                      <div className="flex items-center gap-2 font-mono-num">
                        <span>{formatCurrency(tx.amount, tx.currency, locale)}</span>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => void deleteFinanceTransaction(tx.id).then(refreshAll)}
                        >
                          {dict.finance.delete}
                        </Button>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle>{dict.finance.budgetsTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handleAddBudget} className="flex gap-2">
              <select
                aria-label={dict.finance.category}
                value={budgetCatId}
                onChange={(e) => setBudgetCatId(e.target.value)}
                className="flex h-9 flex-1 rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-2 text-sm"
              >
                <option value="">{dict.finance.category}</option>
                {expenseCategories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {locale === "es" ? c.name_es : c.name_en}
                  </option>
                ))}
              </select>
              <Input
                aria-label={dict.finance.budgetAmount}
                className="w-28"
                value={budgetAmount}
                onChange={(e) => setBudgetAmount(e.target.value)}
              />
              <Button type="submit" size="sm">
                {dict.finance.addBudget}
              </Button>
            </form>

            {budgets.length === 0 ? (
              <p className="text-xs text-[var(--muted-foreground)]">{dict.finance.budgetsEmpty}</p>
            ) : (
              <ul className="space-y-2.5">
                {budgets.map((b) => (
                  <li key={b.id} className="rounded-[6px] border border-[var(--border)] p-2.5 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold">
                        {locale === "es" ? b.category_name_es : b.category_name_en}
                      </span>
                      <div className="flex items-center gap-2 font-mono-num">
                        <span>
                          {formatCurrency(b.spent_amount, b.currency, locale)} /{" "}
                          {formatCurrency(b.amount, b.currency, locale)}
                        </span>
                        <Badge variant={b.is_exceeded ? "bearish" : "bullish"}>
                          {formatDecimal(b.usage_percent, locale, 0)}%
                        </Badge>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => void deleteBudget(b.id).then(refreshAll)}
                        >
                          {dict.finance.delete}
                        </Button>
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>

        <Card className="lg:col-span-6">
          <CardHeader>
            <CardTitle>{dict.finance.goalsTitle}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handleAddGoal} className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <Input
                aria-label={dict.finance.goalName}
                placeholder={dict.finance.goalName}
                value={goalName}
                onChange={(e) => setGoalName(e.target.value)}
              />
              <Input
                aria-label={dict.finance.goalTarget}
                placeholder={dict.finance.goalTarget}
                value={goalTarget}
                onChange={(e) => setGoalTarget(e.target.value)}
              />
              <Button type="submit" size="sm">
                {dict.finance.addGoal}
              </Button>
            </form>

            {goals.length === 0 ? (
              <p className="text-xs text-[var(--muted-foreground)]">{dict.finance.goalsEmpty}</p>
            ) : (
              <ul className="space-y-2.5">
                {goals.map((g) => (
                  <li key={g.id} className="rounded-[6px] border border-[var(--border)] p-2.5 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold">{g.name}</span>
                      <div className="flex items-center gap-2 font-mono-num">
                        <span>
                          {formatCurrency(g.current_amount, g.currency, locale)} /{" "}
                          {formatCurrency(g.target_amount, g.currency, locale)}
                        </span>
                        <Badge variant={g.status === "COMPLETED" ? "bullish" : "outline"}>
                          {formatDecimal(g.progress_percent, locale, 0)}%
                        </Badge>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => void deleteSavingsGoal(g.id).then(refreshAll)}
                        >
                          {dict.finance.delete}
                        </Button>
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function KpiCard({
  label,
  value,
  highlight = false,
  tone,
}: {
  label: string;
  value: string;
  highlight?: boolean;
  tone?: "bullish" | "bearish";
}) {
  const colorClass =
    tone === "bullish"
      ? "text-[var(--bullish)]"
      : tone === "bearish"
        ? "text-[var(--bearish)]"
        : highlight
          ? "text-[var(--primary)]"
          : "text-[var(--foreground)]";

  return (
    <div className="rounded-[6px] border border-[var(--border)] bg-[var(--surface)] p-3">
      <p className="text-[11px] font-medium text-[var(--muted-foreground)]">{label}</p>
      <p className={`mt-1 text-base font-bold font-mono-num ${colorClass}`}>{value}</p>
    </div>
  );
}
