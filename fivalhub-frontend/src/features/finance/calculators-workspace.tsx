"use client";

import * as React from "react";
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
  runCompoundInterest,
  runDCASimulation,
  runDividendProjection,
  runInflation,
  runInvestmentReturn,
  runLoanAmortization,
  type CompoundInterestResponse,
  type DCAResponse,
  type DividendResponse,
  type InflationResponse,
  type InvestmentReturnResponse,
  type LoanResponse,
} from "@/services/calculators";

type CalcTab = "compound" | "loan" | "roi" | "inflation" | "dividend" | "dca";

interface CalculatorsWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
}

export function CalculatorsWorkspace({ locale, dict }: CalculatorsWorkspaceProps) {
  const { baseCurrency, themeMode } = useAuth();
  const [activeTab, setActiveTab] = React.useState<CalcTab>("compound");
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  // Inputs (kept as strings for Decimal fidelity)
  const [principal, setPrincipal] = React.useState("10000");
  const [monthlyContribution, setMonthlyContribution] = React.useState("250");
  const [annualRate, setAnnualRate] = React.useState("8");
  const [years, setYears] = React.useState("10");
  const [compounding, setCompounding] = React.useState("12");

  const [loanPrincipal, setLoanPrincipal] = React.useState("25000");
  const [loanRate, setLoanRate] = React.useState("9.5");
  const [termMonths, setTermMonths] = React.useState("60");

  const [roiInitial, setRoiInitial] = React.useState("5000");
  const [roiFinal, setRoiFinal] = React.useState("8200");
  const [roiYears, setRoiYears] = React.useState("4");
  const [roiDividends, setRoiDividends] = React.useState("300");

  const [infAmount, setInfAmount] = React.useState("10000");
  const [infRate, setInfRate] = React.useState("3.5");
  const [infYears, setInfYears] = React.useState("10");

  const [divInitial, setDivInitial] = React.useState("20000");
  const [divYield, setDivYield] = React.useState("4.2");
  const [divGrowth, setDivGrowth] = React.useState("5");
  const [divYears, setDivYears] = React.useState("10");
  const [divReinvest, setDivReinvest] = React.useState(true);

  const [dcaContribution, setDcaContribution] = React.useState("500");
  const [dcaPrices, setDcaPrices] = React.useState("100, 95, 105, 110, 102, 118");

  // Results
  const [compoundRes, setCompoundRes] = React.useState<CompoundInterestResponse | null>(null);
  const [loanRes, setLoanRes] = React.useState<LoanResponse | null>(null);
  const [roiRes, setRoiRes] = React.useState<InvestmentReturnResponse | null>(null);
  const [infRes, setInfRes] = React.useState<InflationResponse | null>(null);
  const [divRes, setDivRes] = React.useState<DividendResponse | null>(null);
  const [dcaRes, setDcaRes] = React.useState<DCAResponse | null>(null);

  const isDark = themeMode === "dark";

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      if (activeTab === "compound") {
        setCompoundRes(
          await runCompoundInterest({
            principal,
            monthly_contribution: monthlyContribution,
            annual_rate_percent: annualRate,
            years: Number(years),
            compounding_per_year: Number(compounding) as 1 | 2 | 4 | 12 | 365,
          }),
        );
      } else if (activeTab === "loan") {
        setLoanRes(
          await runLoanAmortization({
            principal: loanPrincipal,
            annual_rate_percent: loanRate,
            term_months: Number(termMonths),
          }),
        );
      } else if (activeTab === "roi") {
        setRoiRes(
          await runInvestmentReturn({
            initial_investment: roiInitial,
            final_value: roiFinal,
            years: roiYears,
            dividends: roiDividends,
          }),
        );
      } else if (activeTab === "inflation") {
        setInfRes(
          await runInflation({
            amount: infAmount,
            annual_inflation_percent: infRate,
            years: Number(infYears),
          }),
        );
      } else if (activeTab === "dividend") {
        setDivRes(
          await runDividendProjection({
            initial_investment: divInitial,
            dividend_yield_percent: divYield,
            annual_dividend_growth_percent: divGrowth,
            years: Number(divYears),
            reinvest_dividends: divReinvest,
          }),
        );
      } else if (activeTab === "dca") {
        const parsedPrices = dcaPrices
          .split(",")
          .map((p) => p.trim())
          .filter(Boolean);
        setDcaRes(
          await runDCASimulation({
            contribution_per_period: dcaContribution,
            prices: parsedPrices,
          }),
        );
      }
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.calculators.error));
    } finally {
      setLoading(false);
    }
  };

  const compoundChartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!compoundRes || compoundRes.schedule.length === 0) return null;
    const textColor = isDark ? "#94a3b8" : "#475569";
    const gridBorder = isDark ? "#1e293b" : "#e2e8f0";
    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      legend: { textStyle: { color: textColor, fontSize: 11 } },
      grid: { left: 60, right: 16, top: 32, bottom: 24 },
      xAxis: {
        type: "category",
        data: compoundRes.schedule.map((row) => `Y${row.year}`),
        axisLabel: { color: textColor, fontSize: 11 },
      },
      yAxis: {
        type: "value",
        splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
        axisLabel: { color: textColor, fontSize: 11 },
      },
      series: [
        {
          name: dict.calculators.resFinalBalance,
          type: "line",
          data: compoundRes.schedule.map((r) => Number(r.balance)),
          lineStyle: { color: isDark ? "#14b8a6" : "#0f766e", width: 2 },
          areaStyle: { color: isDark ? "rgba(20,184,166,0.14)" : "rgba(15,118,110,0.10)" },
        },
        {
          name: dict.calculators.resTotalContributed,
          type: "line",
          data: compoundRes.schedule.map((r) => Number(r.contributed)),
          lineStyle: { color: isDark ? "#3b82f6" : "#1e3a8a", width: 1.5, type: "dashed" },
        },
      ],
    };
  }, [compoundRes, isDark, dict.calculators.resFinalBalance, dict.calculators.resTotalContributed]);

  const tabs: { id: CalcTab; label: string }[] = [
    { id: "compound", label: dict.calculators.tabs.compound },
    { id: "loan", label: dict.calculators.tabs.loan },
    { id: "roi", label: dict.calculators.tabs.roi },
    { id: "inflation", label: dict.calculators.tabs.inflation },
    { id: "dividend", label: dict.calculators.tabs.dividend },
    { id: "dca", label: dict.calculators.tabs.dca },
  ];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-1.5" role="tablist">
        {tabs.map((tab) => (
          <Button
            key={tab.id}
            type="button"
            role="tab"
            aria-selected={activeTab === tab.id}
            variant={activeTab === tab.id ? "default" : "outline"}
            size="sm"
            onClick={() => {
              setActiveTab(tab.id);
              setError(null);
            }}
            className="h-8 px-3 text-xs"
          >
            {tab.label}
          </Button>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>{tabs.find((t) => t.id === activeTab)?.label}</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-3.5">
              {activeTab === "compound" && (
                <>
                  <div className="space-y-1">
                    <Label htmlFor="calc-principal">{dict.calculators.principal}</Label>
                    <Input id="calc-principal" value={principal} onChange={(e) => setPrincipal(e.target.value)} />
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor="calc-monthly">{dict.calculators.monthlyContribution}</Label>
                    <Input id="calc-monthly" value={monthlyContribution} onChange={(e) => setMonthlyContribution(e.target.value)} />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="calc-rate">{dict.calculators.annualRate}</Label>
                      <Input id="calc-rate" value={annualRate} onChange={(e) => setAnnualRate(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="calc-years">{dict.calculators.years}</Label>
                      <Input id="calc-years" type="number" value={years} onChange={(e) => setYears(e.target.value)} />
                    </div>
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor="calc-compounding">{dict.calculators.compounding}</Label>
                    <select
                      id="calc-compounding"
                      value={compounding}
                      onChange={(e) => setCompounding(e.target.value)}
                      className="flex h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--surface)] px-3 text-sm"
                    >
                      <option value="1">1 (Anual)</option>
                      <option value="4">4 (Trimestral)</option>
                      <option value="12">12 (Mensual)</option>
                      <option value="365">365 (Diaria)</option>
                    </select>
                  </div>
                </>
              )}

              {activeTab === "loan" && (
                <>
                  <div className="space-y-1">
                    <Label htmlFor="loan-principal">{dict.calculators.principal}</Label>
                    <Input id="loan-principal" value={loanPrincipal} onChange={(e) => setLoanPrincipal(e.target.value)} />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="loan-rate">{dict.calculators.annualRate}</Label>
                      <Input id="loan-rate" value={loanRate} onChange={(e) => setLoanRate(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="loan-months">{dict.calculators.termMonths}</Label>
                      <Input id="loan-months" type="number" value={termMonths} onChange={(e) => setTermMonths(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "roi" && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="roi-init">{dict.calculators.initialInvestment}</Label>
                      <Input id="roi-init" value={roiInitial} onChange={(e) => setRoiInitial(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="roi-final">{dict.calculators.finalValue}</Label>
                      <Input id="roi-final" value={roiFinal} onChange={(e) => setRoiFinal(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="roi-years">{dict.calculators.years}</Label>
                      <Input id="roi-years" value={roiYears} onChange={(e) => setRoiYears(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="roi-div">{dict.calculators.dividends}</Label>
                      <Input id="roi-div" value={roiDividends} onChange={(e) => setRoiDividends(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "inflation" && (
                <>
                  <div className="space-y-1">
                    <Label htmlFor="inf-amount">{dict.calculators.amount}</Label>
                    <Input id="inf-amount" value={infAmount} onChange={(e) => setInfAmount(e.target.value)} />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="inf-rate">{dict.calculators.inflationRate}</Label>
                      <Input id="inf-rate" value={infRate} onChange={(e) => setInfRate(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="inf-years">{dict.calculators.years}</Label>
                      <Input id="inf-years" type="number" value={infYears} onChange={(e) => setInfYears(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "dividend" && (
                <>
                  <div className="space-y-1">
                    <Label htmlFor="div-init">{dict.calculators.initialInvestment}</Label>
                    <Input id="div-init" value={divInitial} onChange={(e) => setDivInitial(e.target.value)} />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="div-yield">{dict.calculators.dividendYield}</Label>
                      <Input id="div-yield" value={divYield} onChange={(e) => setDivYield(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="div-growth">{dict.calculators.dividendGrowth}</Label>
                      <Input id="div-growth" value={divGrowth} onChange={(e) => setDivGrowth(e.target.value)} />
                    </div>
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor="div-years">{dict.calculators.years}</Label>
                    <Input id="div-years" type="number" value={divYears} onChange={(e) => setDivYears(e.target.value)} />
                  </div>
                  <label className="flex items-center gap-2 text-xs text-[var(--foreground)] cursor-pointer">
                    <input
                      type="checkbox"
                      checked={divReinvest}
                      onChange={(e) => setDivReinvest(e.target.checked)}
                    />
                    {dict.calculators.reinvest}
                  </label>
                </>
              )}

              {activeTab === "dca" && (
                <>
                  <div className="space-y-1">
                    <Label htmlFor="dca-contrib">{dict.calculators.dcaContribution}</Label>
                    <Input id="dca-contrib" value={dcaContribution} onChange={(e) => setDcaContribution(e.target.value)} />
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor="dca-prices">{dict.calculators.dcaPrices}</Label>
                    <Input id="dca-prices" value={dcaPrices} onChange={(e) => setDcaPrices(e.target.value)} />
                  </div>
                </>
              )}

              {error && (
                <div
                  role="alert"
                  className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
                >
                  {error}
                </div>
              )}

              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? dict.calculators.calculating : dict.calculators.calculate}
              </Button>
            </form>
          </CardContent>
        </Card>

        <Card className="lg:col-span-7">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>{dict.calculators.badge}</CardTitle>
            <Badge variant="outline">{baseCurrency}</Badge>
          </CardHeader>
          <CardContent className="space-y-5">
            {activeTab === "compound" && compoundRes && (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <KpiBox label={dict.calculators.resFinalBalance} value={formatCurrency(compoundRes.final_balance, baseCurrency, locale)} highlight />
                  <KpiBox label={dict.calculators.resTotalContributed} value={formatCurrency(compoundRes.total_contributed, baseCurrency, locale)} />
                  <KpiBox label={dict.calculators.resTotalInterest} value={formatCurrency(compoundRes.total_interest, baseCurrency, locale)} />
                </div>
                {compoundChartOption && <EChartsBox option={compoundChartOption} height={260} />}
              </>
            )}

            {activeTab === "loan" && loanRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resMonthlyPayment} value={formatCurrency(loanRes.monthly_payment, baseCurrency, locale)} highlight />
                <KpiBox label={dict.calculators.resTotalPayment} value={formatCurrency(loanRes.total_payment, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resLoanInterest} value={formatCurrency(loanRes.total_interest, baseCurrency, locale)} />
              </div>
            )}

            {activeTab === "roi" && roiRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resNetProfit} value={formatCurrency(roiRes.net_profit, baseCurrency, locale)} highlight />
                <KpiBox label={dict.calculators.resRoi} value={`${formatDecimal(roiRes.roi_percent, locale, 2)}%`} />
                <KpiBox label={dict.calculators.resCagr} value={roiRes.cagr_percent ? `${formatDecimal(roiRes.cagr_percent, locale, 2)}%` : "—"} />
              </div>
            )}

            {activeTab === "inflation" && infRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resFutureEquiv} value={formatCurrency(infRes.future_equivalent_amount, baseCurrency, locale)} highlight />
                <KpiBox label={dict.calculators.resRealPower} value={formatCurrency(infRes.real_purchasing_power, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resLossPct} value={`${formatDecimal(infRes.purchasing_power_loss_percent, locale, 2)}%`} />
              </div>
            )}

            {activeTab === "dividend" && divRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resAnnualDividend} value={formatCurrency(divRes.final_annual_dividend, baseCurrency, locale)} highlight />
                <KpiBox label={dict.calculators.resTotalDividends} value={formatCurrency(divRes.total_dividends_received, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resYieldOnCost} value={`${formatDecimal(divRes.yield_on_cost_percent, locale, 2)}%`} />
              </div>
            )}

            {activeTab === "dca" && dcaRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resFinalBalance} value={formatCurrency(dcaRes.final_value, baseCurrency, locale)} highlight />
                <KpiBox label={dict.calculators.resAverageCost} value={formatDecimal(dcaRes.average_cost, locale, 4)} />
                <KpiBox label={dict.calculators.resTotalUnits} value={formatDecimal(dcaRes.total_units, locale, 4)} />
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function KpiBox({
  label,
  value,
  highlight = false,
}: {
  label: string;
  value: string;
  highlight?: boolean;
}) {
  return (
    <div className="rounded-[6px] border border-[var(--border)] bg-[var(--background)] p-3">
      <p className="text-[11px] font-medium text-[var(--muted-foreground)]">{label}</p>
      <p
        className={`mt-1 text-lg font-bold font-mono-num ${
          highlight ? "text-[var(--primary)]" : "text-[var(--foreground)]"
        }`}
      >
        {value}
      </p>
    </div>
  );
}
