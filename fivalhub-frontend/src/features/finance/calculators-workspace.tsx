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
  deleteSavedCalculation,
  listSavedCalculations,
  runBreakEven,
  runCompoundInterest,
  runCurrencyConversion,
  runDCASimulation,
  runDividendProjection,
  runEmergencyFund,
  runInflation,
  runInvestmentReturn,
  runLoanAmortization,
  runMortgage,
  runPositionSize,
  runRealReturn,
  runRetirement,
  runSavingsGoal,
  saveCalculation,
  type BreakEvenResponse,
  type CalculatorTypeEnum,
  type CompoundInterestResponse,
  type CurrencyConversionResponse,
  type DCAResponse,
  type DividendResponse,
  type EmergencyFundResponse,
  type InflationResponse,
  type InvestmentReturnResponse,
  type LoanResponse,
  type MortgageResponse,
  type PositionSizeResponse,
  type RealReturnResponse,
  type RetirementResponse,
  type SavedCalculation,
  type SavingsGoalResponse,
} from "@/services/calculators";

type CalcTab = CalculatorTypeEnum;

interface CalculatorsWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
  initialTab?: CalcTab;
}

export function CalculatorsWorkspace({
  locale,
  dict,
  initialTab = "compound-interest",
}: CalculatorsWorkspaceProps) {
  const { user, baseCurrency, themeMode } = useAuth();
  const [activeTab, setActiveTab] = React.useState<CalcTab>(initialTab);

  React.useEffect(() => {
    setActiveTab(initialTab);
  }, [initialTab]);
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

  // 8 new calculators inputs
  const [homePrice, setHomePrice] = React.useState("350000");
  const [downPayment, setDownPayment] = React.useState("70000");
  const [mortgageRate, setMortgageRate] = React.useState("6.5");
  const [mortgageYears, setMortgageYears] = React.useState("30");
  const [propertyTax, setPropertyTax] = React.useState("3600");
  const [homeInsurance, setHomeInsurance] = React.useState("1200");
  const [monthlyHoa, setMonthlyHoa] = React.useState("150");

  const [currentAge, setCurrentAge] = React.useState("30");
  const [retirementAge, setRetirementAge] = React.useState("60");
  const [retSavings, setRetSavings] = React.useState("25000");
  const [retMonthly, setRetMonthly] = React.useState("800");
  const [retReturn, setRetReturn] = React.useState("7.5");
  const [retInflation, setRetInflation] = React.useState("2.5");
  const [retDesiredIncome, setRetDesiredIncome] = React.useState("48000");
  const [retSwr, setRetSwr] = React.useState("4");

  const [goalTarget, setGoalTarget] = React.useState("50000");
  const [goalCurrent, setGoalCurrent] = React.useState("5000");
  const [goalRate, setGoalRate] = React.useState("6");
  const [goalYears, setGoalYears] = React.useState("5");

  const [efExpenses, setEfExpenses] = React.useState("2500");
  const [efMonths, setEfMonths] = React.useState("6");
  const [efCurrent, setEfCurrent] = React.useState("4000");
  const [efCapacity, setEfCapacity] = React.useState("500");

  const [fxAmount, setFxAmount] = React.useState("1000");
  const [fxRate, setFxRate] = React.useState("0.92");
  const [fxFeePct, setFxFeePct] = React.useState("1.5");
  const [fxFixedFee, setFxFixedFee] = React.useState("5");

  const [beFixedCosts, setBeFixedCosts] = React.useState("12000");
  const [beVarCost, setBeVarCost] = React.useState("20");
  const [bePrice, setBePrice] = React.useState("50");

  const [posBalance, setPosBalance] = React.useState("25000");
  const [posRiskPct, setPosRiskPct] = React.useState("1");
  const [posEntry, setPosEntry] = React.useState("100");
  const [posStop, setPosStop] = React.useState("95");
  const [posTarget, setPosTarget] = React.useState("115");

  const [rrNominal, setRrNominal] = React.useState("10");
  const [rrInflation, setRrInflation] = React.useState("3");
  const [rrTax, setRrTax] = React.useState("15");
  const [rrInitial, setRrInitial] = React.useState("10000");
  const [rrYears, setRrYears] = React.useState("10");

  // Results
  const [compoundRes, setCompoundRes] = React.useState<CompoundInterestResponse | null>(null);
  const [loanRes, setLoanRes] = React.useState<LoanResponse | null>(null);
  const [roiRes, setRoiRes] = React.useState<InvestmentReturnResponse | null>(null);
  const [infRes, setInfRes] = React.useState<InflationResponse | null>(null);
  const [divRes, setDivRes] = React.useState<DividendResponse | null>(null);
  const [dcaRes, setDcaRes] = React.useState<DCAResponse | null>(null);
  const [mortgageRes, setMortgageRes] = React.useState<MortgageResponse | null>(null);
  const [retirementRes, setRetirementRes] = React.useState<RetirementResponse | null>(null);
  const [savingsGoalRes, setSavingsGoalRes] = React.useState<SavingsGoalResponse | null>(null);
  const [emergencyFundRes, setEmergencyFundRes] = React.useState<EmergencyFundResponse | null>(null);
  const [fxRes, setFxRes] = React.useState<CurrencyConversionResponse | null>(null);
  const [breakEvenRes, setBreakEvenRes] = React.useState<BreakEvenResponse | null>(null);
  const [positionSizeRes, setPositionSizeRes] = React.useState<PositionSizeResponse | null>(null);
  const [realReturnRes, setRealReturnRes] = React.useState<RealReturnResponse | null>(null);

  // Saved calculations state
  const [saveTitle, setSaveTitle] = React.useState("");
  const [saving, setSaving] = React.useState(false);
  const [saveNotice, setSaveNotice] = React.useState<string | null>(null);
  const [savedItems, setSavedItems] = React.useState<SavedCalculation[]>([]);

  const isDark = themeMode === "dark";

  React.useEffect(() => {
    if (!user) {
      setSavedItems([]);
      return;
    }
    let cancelled = false;
    listSavedCalculations()
      .then((items) => {
        if (!cancelled) setSavedItems(items);
      })
      .catch(() => {
        if (!cancelled) setSavedItems([]);
      });
    return () => {
      cancelled = true;
    };
  }, [user]);

  const buildCurrentPayload = React.useCallback((): Record<string, unknown> => {
    switch (activeTab) {
      case "compound-interest":
        return {
          principal,
          monthly_contribution: monthlyContribution,
          annual_rate_percent: annualRate,
          years: Number(years),
          compounding_per_year: Number(compounding) as 1 | 2 | 4 | 12 | 365,
        };
      case "loan":
        return {
          principal: loanPrincipal,
          annual_rate_percent: loanRate,
          term_months: Number(termMonths),
        };
      case "investment-return":
        return {
          initial_investment: roiInitial,
          final_value: roiFinal,
          years: roiYears,
          dividends: roiDividends,
        };
      case "inflation":
        return {
          amount: infAmount,
          annual_inflation_percent: infRate,
          years: Number(infYears),
        };
      case "dividend":
        return {
          initial_investment: divInitial,
          dividend_yield_percent: divYield,
          annual_dividend_growth_percent: divGrowth,
          years: Number(divYears),
          reinvest_dividends: divReinvest,
        };
      case "dca":
        return {
          contribution_per_period: dcaContribution,
          prices: dcaPrices
            .split(",")
            .map((p) => p.trim())
            .filter(Boolean),
        };
      case "mortgage":
        return {
          home_price: homePrice,
          down_payment: downPayment,
          annual_rate_percent: mortgageRate,
          term_years: Number(mortgageYears),
          annual_property_tax: propertyTax,
          annual_insurance: homeInsurance,
          monthly_hoa: monthlyHoa,
        };
      case "retirement":
        return {
          current_age: Number(currentAge),
          retirement_age: Number(retirementAge),
          current_savings: retSavings,
          monthly_contribution: retMonthly,
          annual_return_percent: retReturn,
          annual_inflation_percent: retInflation,
          desired_annual_income: retDesiredIncome,
          safe_withdrawal_rate_percent: retSwr,
        };
      case "savings-goal":
        return {
          target_amount: goalTarget,
          current_savings: goalCurrent,
          annual_rate_percent: goalRate,
          years: Number(goalYears),
        };
      case "emergency-fund":
        return {
          monthly_essential_expenses: efExpenses,
          target_months: Number(efMonths),
          current_emergency_savings: efCurrent,
          monthly_savings_capacity: efCapacity,
        };
      case "currency-conversion":
        return {
          amount: fxAmount,
          exchange_rate: fxRate,
          fee_percent: fxFeePct,
          fixed_fee: fxFixedFee,
        };
      case "break-even":
        return {
          fixed_costs: beFixedCosts,
          variable_cost_per_unit: beVarCost,
          price_per_unit: bePrice,
        };
      case "position-size":
        return {
          account_balance: posBalance,
          risk_percent: posRiskPct,
          entry_price: posEntry,
          stop_loss_price: posStop,
          target_price: posTarget.trim() ? posTarget.trim() : null,
        };
      case "real-return":
        return {
          nominal_return_percent: rrNominal,
          inflation_percent: rrInflation,
          tax_rate_percent: rrTax,
          initial_investment: rrInitial,
          years: Number(rrYears),
        };
      default:
        return {};
    }
  }, [
    activeTab,
    principal,
    monthlyContribution,
    annualRate,
    years,
    compounding,
    loanPrincipal,
    loanRate,
    termMonths,
    roiInitial,
    roiFinal,
    roiYears,
    roiDividends,
    infAmount,
    infRate,
    infYears,
    divInitial,
    divYield,
    divGrowth,
    divYears,
    divReinvest,
    dcaContribution,
    dcaPrices,
    homePrice,
    downPayment,
    mortgageRate,
    mortgageYears,
    propertyTax,
    homeInsurance,
    monthlyHoa,
    currentAge,
    retirementAge,
    retSavings,
    retMonthly,
    retReturn,
    retInflation,
    retDesiredIncome,
    retSwr,
    goalTarget,
    goalCurrent,
    goalRate,
    goalYears,
    efExpenses,
    efMonths,
    efCurrent,
    efCapacity,
    fxAmount,
    fxRate,
    fxFeePct,
    fxFixedFee,
    beFixedCosts,
    beVarCost,
    bePrice,
    posBalance,
    posRiskPct,
    posEntry,
    posStop,
    posTarget,
    rrNominal,
    rrInflation,
    rrTax,
    rrInitial,
    rrYears,
  ]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSaveNotice(null);
    setLoading(true);
    try {
      const payload = buildCurrentPayload();
      switch (activeTab) {
        case "compound-interest":
          setCompoundRes(await runCompoundInterest(payload as never));
          break;
        case "loan":
          setLoanRes(await runLoanAmortization(payload as never));
          break;
        case "investment-return":
          setRoiRes(await runInvestmentReturn(payload as never));
          break;
        case "inflation":
          setInfRes(await runInflation(payload as never));
          break;
        case "dividend":
          setDivRes(await runDividendProjection(payload as never));
          break;
        case "dca":
          setDcaRes(await runDCASimulation(payload as never));
          break;
        case "mortgage":
          setMortgageRes(await runMortgage(payload as never));
          break;
        case "retirement":
          setRetirementRes(await runRetirement(payload as never));
          break;
        case "savings-goal":
          setSavingsGoalRes(await runSavingsGoal(payload as never));
          break;
        case "emergency-fund":
          setEmergencyFundRes(await runEmergencyFund(payload as never));
          break;
        case "currency-conversion":
          setFxRes(await runCurrencyConversion(payload as never));
          break;
        case "break-even":
          setBreakEvenRes(await runBreakEven(payload as never));
          break;
        case "position-size":
          setPositionSizeRes(await runPositionSize(payload as never));
          break;
        case "real-return":
          setRealReturnRes(await runRealReturn(payload as never));
          break;
      }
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
      const activeLabel = tabs.find((t) => t.id === activeTab)?.label ?? activeTab;
      const created = await saveCalculation({
        calculator_type: activeTab,
        title: saveTitle.trim() || activeLabel,
        input_parameters: buildCurrentPayload(),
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

  const retirementChartOption = React.useMemo<echarts.EChartsOption | null>(() => {
    if (!retirementRes || retirementRes.schedule.length === 0) return null;
    const textColor = isDark ? "#94a3b8" : "#475569";
    const gridBorder = isDark ? "#1e293b" : "#e2e8f0";
    return {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      legend: { textStyle: { color: textColor, fontSize: 11 } },
      grid: { left: 64, right: 16, top: 32, bottom: 24 },
      xAxis: {
        type: "category",
        data: retirementRes.schedule.map((row) => `${row.age}`),
        axisLabel: { color: textColor, fontSize: 11 },
      },
      yAxis: {
        type: "value",
        splitLine: { lineStyle: { color: gridBorder, type: "dashed" } },
        axisLabel: { color: textColor, fontSize: 11 },
      },
      series: [
        {
          name: dict.calculators.resNominalBalance,
          type: "line",
          data: retirementRes.schedule.map((r) => Number(r.nominal_balance)),
          lineStyle: { color: isDark ? "#14b8a6" : "#0f766e", width: 2 },
          areaStyle: { color: isDark ? "rgba(20,184,166,0.14)" : "rgba(15,118,110,0.10)" },
        },
        {
          name: dict.calculators.resRealBalance,
          type: "line",
          data: retirementRes.schedule.map((r) => Number(r.real_balance)),
          lineStyle: { color: isDark ? "#3b82f6" : "#1e3a8a", width: 1.5, type: "dashed" },
        },
      ],
    };
  }, [retirementRes, isDark, dict.calculators.resNominalBalance, dict.calculators.resRealBalance]);

  const tabs: { id: CalcTab; label: string }[] = [
    { id: "compound-interest", label: dict.calculators.tabs.compound },
    { id: "loan", label: dict.calculators.tabs.loan },
    { id: "investment-return", label: dict.calculators.tabs.roi },
    { id: "inflation", label: dict.calculators.tabs.inflation },
    { id: "dividend", label: dict.calculators.tabs.dividend },
    { id: "dca", label: dict.calculators.tabs.dca },
    { id: "mortgage", label: dict.calculators.tabs.mortgage },
    { id: "retirement", label: dict.calculators.tabs.retirement },
    { id: "savings-goal", label: dict.calculators.tabs.savingsGoal },
    { id: "emergency-fund", label: dict.calculators.tabs.emergencyFund },
    { id: "currency-conversion", label: dict.calculators.tabs.currencyConversion },
    { id: "break-even", label: dict.calculators.tabs.breakEven },
    { id: "position-size", label: dict.calculators.tabs.positionSize },
    { id: "real-return", label: dict.calculators.tabs.realReturn },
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
              setSaveNotice(null);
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
              {activeTab === "compound-interest" && (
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
                      <option value="1">1</option>
                      <option value="2">2</option>
                      <option value="4">4</option>
                      <option value="12">12</option>
                      <option value="365">365</option>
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

              {activeTab === "investment-return" && (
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

              {activeTab === "mortgage" && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="mort-price">{dict.calculators.homePrice}</Label>
                      <Input id="mort-price" value={homePrice} onChange={(e) => setHomePrice(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="mort-down">{dict.calculators.downPayment}</Label>
                      <Input id="mort-down" value={downPayment} onChange={(e) => setDownPayment(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="mort-rate">{dict.calculators.annualRate}</Label>
                      <Input id="mort-rate" value={mortgageRate} onChange={(e) => setMortgageRate(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="mort-years">{dict.calculators.years}</Label>
                      <Input id="mort-years" type="number" value={mortgageYears} onChange={(e) => setMortgageYears(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-3 gap-2">
                    <div className="space-y-1">
                      <Label htmlFor="mort-tax">{dict.calculators.propertyTaxAnnual}</Label>
                      <Input id="mort-tax" value={propertyTax} onChange={(e) => setPropertyTax(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="mort-ins">{dict.calculators.insuranceAnnual}</Label>
                      <Input id="mort-ins" value={homeInsurance} onChange={(e) => setHomeInsurance(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="mort-hoa">{dict.calculators.monthlyHoa}</Label>
                      <Input id="mort-hoa" value={monthlyHoa} onChange={(e) => setMonthlyHoa(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "retirement" && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="ret-cur-age">{dict.calculators.currentAge}</Label>
                      <Input id="ret-cur-age" type="number" value={currentAge} onChange={(e) => setCurrentAge(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="ret-age">{dict.calculators.retirementAge}</Label>
                      <Input id="ret-age" type="number" value={retirementAge} onChange={(e) => setRetirementAge(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="ret-sav">{dict.calculators.currentSavings}</Label>
                      <Input id="ret-sav" value={retSavings} onChange={(e) => setRetSavings(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="ret-mon">{dict.calculators.monthlyContribution}</Label>
                      <Input id="ret-mon" value={retMonthly} onChange={(e) => setRetMonthly(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="ret-return">{dict.calculators.annualReturn}</Label>
                      <Input id="ret-return" value={retReturn} onChange={(e) => setRetReturn(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="ret-inf">{dict.calculators.inflationRate}</Label>
                      <Input id="ret-inf" value={retInflation} onChange={(e) => setRetInflation(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="ret-income">{dict.calculators.desiredAnnualIncome}</Label>
                      <Input id="ret-income" value={retDesiredIncome} onChange={(e) => setRetDesiredIncome(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="ret-swr">{dict.calculators.safeWithdrawalRate}</Label>
                      <Input id="ret-swr" value={retSwr} onChange={(e) => setRetSwr(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "savings-goal" && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="goal-target">{dict.calculators.targetAmount}</Label>
                      <Input id="goal-target" value={goalTarget} onChange={(e) => setGoalTarget(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="goal-current">{dict.calculators.currentSavings}</Label>
                      <Input id="goal-current" value={goalCurrent} onChange={(e) => setGoalCurrent(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="goal-rate">{dict.calculators.annualRate}</Label>
                      <Input id="goal-rate" value={goalRate} onChange={(e) => setGoalRate(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="goal-years">{dict.calculators.years}</Label>
                      <Input id="goal-years" type="number" value={goalYears} onChange={(e) => setGoalYears(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "emergency-fund" && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="ef-exp">{dict.calculators.monthlyExpenses}</Label>
                      <Input id="ef-exp" value={efExpenses} onChange={(e) => setEfExpenses(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="ef-months">{dict.calculators.targetMonths}</Label>
                      <Input id="ef-months" type="number" value={efMonths} onChange={(e) => setEfMonths(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="ef-cur">{dict.calculators.currentSavings}</Label>
                      <Input id="ef-cur" value={efCurrent} onChange={(e) => setEfCurrent(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="ef-cap">{dict.calculators.monthlySavingsCapacity}</Label>
                      <Input id="ef-cap" value={efCapacity} onChange={(e) => setEfCapacity(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "currency-conversion" && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="fx-amount">{dict.calculators.amount}</Label>
                      <Input id="fx-amount" value={fxAmount} onChange={(e) => setFxAmount(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="fx-rate">{dict.calculators.exchangeRate}</Label>
                      <Input id="fx-rate" value={fxRate} onChange={(e) => setFxRate(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="fx-fee-pct">{dict.calculators.feePercent}</Label>
                      <Input id="fx-fee-pct" value={fxFeePct} onChange={(e) => setFxFeePct(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="fx-fixed">{dict.calculators.fixedFee}</Label>
                      <Input id="fx-fixed" value={fxFixedFee} onChange={(e) => setFxFixedFee(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "break-even" && (
                <>
                  <div className="space-y-1">
                    <Label htmlFor="be-fixed">{dict.calculators.fixedCosts}</Label>
                    <Input id="be-fixed" value={beFixedCosts} onChange={(e) => setBeFixedCosts(e.target.value)} />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="be-var">{dict.calculators.variableCost}</Label>
                      <Input id="be-var" value={beVarCost} onChange={(e) => setBeVarCost(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="be-price">{dict.calculators.pricePerUnit}</Label>
                      <Input id="be-price" value={bePrice} onChange={(e) => setBePrice(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "position-size" && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="pos-bal">{dict.calculators.accountBalance}</Label>
                      <Input id="pos-bal" value={posBalance} onChange={(e) => setPosBalance(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="pos-risk">{dict.calculators.riskPercent}</Label>
                      <Input id="pos-risk" value={posRiskPct} onChange={(e) => setPosRiskPct(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-3 gap-2">
                    <div className="space-y-1">
                      <Label htmlFor="pos-entry">{dict.calculators.entryPrice}</Label>
                      <Input id="pos-entry" value={posEntry} onChange={(e) => setPosEntry(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="pos-stop">{dict.calculators.stopLossPrice}</Label>
                      <Input id="pos-stop" value={posStop} onChange={(e) => setPosStop(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="pos-target">{dict.calculators.targetPrice}</Label>
                      <Input id="pos-target" value={posTarget} onChange={(e) => setPosTarget(e.target.value)} />
                    </div>
                  </div>
                </>
              )}

              {activeTab === "real-return" && (
                <>
                  <div className="grid grid-cols-3 gap-2">
                    <div className="space-y-1">
                      <Label htmlFor="rr-nom">{dict.calculators.nominalReturn}</Label>
                      <Input id="rr-nom" value={rrNominal} onChange={(e) => setRrNominal(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="rr-inf">{dict.calculators.inflationRate}</Label>
                      <Input id="rr-inf" value={rrInflation} onChange={(e) => setRrInflation(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="rr-tax">{dict.calculators.taxRate}</Label>
                      <Input id="rr-tax" value={rrTax} onChange={(e) => setRrTax(e.target.value)} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="space-y-1">
                      <Label htmlFor="rr-init">{dict.calculators.initialInvestment}</Label>
                      <Input id="rr-init" value={rrInitial} onChange={(e) => setRrInitial(e.target.value)} />
                    </div>
                    <div className="space-y-1">
                      <Label htmlFor="rr-years">{dict.calculators.years}</Label>
                      <Input id="rr-years" type="number" value={rrYears} onChange={(e) => setRrYears(e.target.value)} />
                    </div>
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

            <div className="mt-4 pt-4 border-t border-[var(--border)] space-y-2">
              {user ? (
                <>
                  <div className="flex gap-2">
                    <Input
                      aria-label={dict.calculators.savePlaceholder}
                      placeholder={dict.calculators.savePlaceholder}
                      value={saveTitle}
                      onChange={(e) => setSaveTitle(e.target.value)}
                    />
                    <Button type="button" variant="outline" onClick={handleSave} disabled={saving}>
                      {saving ? dict.calculators.saving : dict.calculators.saveButton}
                    </Button>
                  </div>
                  {saveNotice && (
                    <p className="text-xs text-[var(--bullish)]" role="status">
                      {saveNotice}
                    </p>
                  )}
                </>
              ) : (
                <p className="text-xs text-[var(--muted-foreground)]">{dict.calculators.loginToSave}</p>
              )}
            </div>
          </CardContent>
        </Card>

        <Card className="lg:col-span-7">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>{dict.calculators.badge}</CardTitle>
            <Badge variant="outline">{baseCurrency}</Badge>
          </CardHeader>
          <CardContent className="space-y-5">
            {activeTab === "compound-interest" && compoundRes && (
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

            {activeTab === "investment-return" && roiRes && (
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

            {activeTab === "mortgage" && mortgageRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resMonthlyPayment} value={formatCurrency(mortgageRes.total_monthly_payment, baseCurrency, locale)} highlight />
                <KpiBox label={dict.calculators.resMonthlyPi} value={formatCurrency(mortgageRes.monthly_principal_interest, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resMonthlyExtras} value={formatCurrency(mortgageRes.monthly_tax_insurance_hoa, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resLoanAmount} value={formatCurrency(mortgageRes.loan_amount, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resLoanInterest} value={formatCurrency(mortgageRes.total_interest, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resTotalCost} value={formatCurrency(mortgageRes.total_cost, baseCurrency, locale)} />
              </div>
            )}

            {activeTab === "retirement" && retirementRes && (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <KpiBox label={dict.calculators.resRealBalance} value={formatCurrency(retirementRes.projected_real_balance, baseCurrency, locale)} highlight />
                  <KpiBox label={dict.calculators.resFireTarget} value={formatCurrency(retirementRes.fire_target_number, baseCurrency, locale)} />
                  <KpiBox label={dict.calculators.resMonthlyWithdrawal} value={formatCurrency(retirementRes.sustainable_monthly_withdrawal, baseCurrency, locale)} />
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant={retirementRes.is_on_track ? "bullish" : "bearish"}>
                    {retirementRes.is_on_track ? dict.calculators.resOnTrack : dict.calculators.resOffTrack}
                  </Badge>
                  {Number(retirementRes.funding_gap) > 0 && (
                    <span className="text-xs text-[var(--muted-foreground)] font-mono-num">
                      {dict.calculators.resFundingGap}: {formatCurrency(retirementRes.funding_gap, baseCurrency, locale)}
                    </span>
                  )}
                </div>
                {retirementChartOption && <EChartsBox option={retirementChartOption} height={260} />}
              </>
            )}

            {activeTab === "savings-goal" && savingsGoalRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resRequiredMonthly} value={formatCurrency(savingsGoalRes.required_monthly_contribution, baseCurrency, locale)} highlight />
                <KpiBox label={dict.calculators.resTotalContributed} value={formatCurrency(savingsGoalRes.total_contributions, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resTotalInterest} value={formatCurrency(savingsGoalRes.total_interest_earned, baseCurrency, locale)} />
              </div>
            )}

            {activeTab === "emergency-fund" && emergencyFundRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resTargetFund} value={formatCurrency(emergencyFundRes.target_fund, baseCurrency, locale)} highlight />
                <KpiBox label={dict.calculators.resAmountRemaining} value={formatCurrency(emergencyFundRes.amount_remaining, baseCurrency, locale)} />
                <KpiBox
                  label={dict.calculators.resMonthsToGoal}
                  value={emergencyFundRes.months_to_goal ? formatDecimal(emergencyFundRes.months_to_goal, locale, 1) : "—"}
                />
                <KpiBox label={dict.calculators.resCoverageMonths} value={formatDecimal(emergencyFundRes.coverage_months_current, locale, 2)} />
                <KpiBox label={dict.calculators.resFundingProgress} value={`${formatDecimal(emergencyFundRes.funding_progress_percent, locale, 2)}%`} />
              </div>
            )}

            {activeTab === "currency-conversion" && fxRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resNetConverted} value={formatDecimal(fxRes.net_converted_amount, locale, 2)} highlight />
                <KpiBox label={dict.calculators.resTotalFee} value={formatDecimal(fxRes.total_fee_in_source, locale, 2)} />
                <KpiBox label={dict.calculators.resEffectiveRate} value={formatDecimal(fxRes.effective_exchange_rate, locale, 6)} />
              </div>
            )}

            {activeTab === "break-even" && breakEvenRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resBreakEvenUnits} value={formatDecimal(breakEvenRes.break_even_units, locale, 2)} highlight />
                <KpiBox label={dict.calculators.resBreakEvenRevenue} value={formatCurrency(breakEvenRes.break_even_revenue, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resContributionMargin} value={formatCurrency(breakEvenRes.contribution_margin_per_unit, baseCurrency, locale)} />
              </div>
            )}

            {activeTab === "position-size" && positionSizeRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resPositionUnits} value={formatDecimal(positionSizeRes.position_units, locale, 4)} highlight />
                <KpiBox label={dict.calculators.resPositionValue} value={formatCurrency(positionSizeRes.position_value, baseCurrency, locale)} />
                <KpiBox label={dict.calculators.resRiskAmount} value={formatCurrency(positionSizeRes.risk_amount, baseCurrency, locale)} />
                <KpiBox
                  label={dict.calculators.resRiskReward}
                  value={positionSizeRes.risk_reward_ratio ? `${formatDecimal(positionSizeRes.risk_reward_ratio, locale, 2)}R` : "—"}
                />
              </div>
            )}

            {activeTab === "real-return" && realReturnRes && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <KpiBox label={dict.calculators.resRealReturn} value={`${formatDecimal(realReturnRes.real_return_percent, locale, 2)}%`} highlight />
                <KpiBox label={dict.calculators.resAfterTaxReturn} value={`${formatDecimal(realReturnRes.after_tax_nominal_return_percent, locale, 2)}%`} />
                <KpiBox label={dict.calculators.resRealFinalValue} value={formatCurrency(realReturnRes.real_final_value, baseCurrency, locale)} />
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {user && (
        <Card>
          <CardHeader>
            <CardTitle>{dict.calculators.savedTitle}</CardTitle>
          </CardHeader>
          <CardContent>
            {savedItems.length === 0 ? (
              <p className="text-xs text-[var(--muted-foreground)]">{dict.calculators.savedEmpty}</p>
            ) : (
              <ul className="divide-y divide-[var(--border)]">
                {savedItems.map((item) => (
                  <li key={item.id} className="py-2.5 flex items-center justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-[var(--foreground)] truncate">{item.title}</p>
                      <p className="text-[11px] text-[var(--muted-foreground)] font-mono-num">
                        {item.calculator_type} · {new Date(item.created_at).toLocaleDateString(locale)}
                      </p>
                    </div>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => handleDeleteSaved(item.id)}
                    >
                      {dict.calculators.deleteSaved}
                    </Button>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      )}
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
