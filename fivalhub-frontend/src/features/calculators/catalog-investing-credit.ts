import type { CalculatorDefinition } from "./types";

export const INVESTING_AND_CREDIT_CALCULATORS: CalculatorDefinition[] = [
  // ==================== 1. INVESTING & WEALTH (8) ====================
  {
    slug: "compound-interest",
    category: "investing",
    title: { es: "Calculadora de Interés Compuesto", en: "Compound Interest Calculator" },
    shortDescription: {
      es: "Proyecta el crecimiento exponencial de tu capital con aportes mensuales y capitalización periódica.",
      en: "Project exponential portfolio growth with recurring monthly contributions and compounding.",
    },
    seoTitle: {
      es: "Calculadora de Interés Compuesto Online (Con Aportes Mensuales)",
      en: "Compound Interest Calculator Online (With Monthly Contributions)",
    },
    seoDescription: {
      es: "Calcula el interés compuesto con precisión Decimal, tabla año a año y gráfico interactivo. Simula aportes mensuales, tasa anual y horizonte temporal gratis.",
      en: "Calculate compound interest with exact Decimal precision, year-by-year schedule, and interactive chart. Free online calculator with monthly deposits.",
    },
    answerSummary: {
      es: "El interés compuesto reinvierte las ganancias de cada periodo sobre el capital acumulado, acelerando el crecimiento del patrimonio a largo plazo.",
      en: "Compound interest reinvests returns each period on top of accumulated capital, accelerating long-term wealth growth.",
    },
    formula: "VF = P × (1 + r/n)^(n·t) + PMT × [((1 + r/n)^(n·t) − 1) / (r/n)]",
    formulaNote: {
      es: "Donde P es el capital inicial, r la tasa anual, n los periodos de capitalización por año, t los años y PMT el aporte por periodo.",
      en: "Where P is initial principal, r is annual rate, n is compounding periods per year, t is years, and PMT is periodic contribution.",
    },
    exampleText: {
      es: "Ejemplo: $10.000 iniciales + $250/mes al 8% anual durante 10 años generan $67.921,45 ($40.000 aportados + $27.921,45 de interés).",
      en: "Example: $10,000 initial + $250/month at 8% annual over 10 years grows to $67,921.45 ($40,000 contributed + $27,921.45 interest).",
    },
    keywords: "interes compuesto compound interest inversion ahorro aportes mensuales crecimiento capital",
    fields: [
      { name: "principal", label: { es: "Capital inicial", en: "Initial principal" }, type: "decimal", defaultValue: "10000" },
      { name: "monthly_contribution", label: { es: "Aporte mensual", en: "Monthly contribution" }, type: "decimal", defaultValue: "250" },
      { name: "annual_rate_percent", label: { es: "Tasa anual (%)", en: "Annual rate (%)" }, type: "decimal", defaultValue: "8" },
      { name: "years", label: { es: "Horizonte (años)", en: "Horizon (years)" }, type: "integer", defaultValue: "10" },
      {
        name: "compounding_per_year",
        label: { es: "Capitalización por año", en: "Compounding per year" },
        type: "select",
        defaultValue: "12",
        options: [
          { value: "1", label: { es: "Anual (1)", en: "Annual (1)" } },
          { value: "4", label: { es: "Trimestral (4)", en: "Quarterly (4)" } },
          { value: "12", label: { es: "Mensual (12)", en: "Monthly (12)" } },
          { value: "365", label: { es: "Diaria (365)", en: "Daily (365)" } },
        ],
      },
    ],
    kpis: [
      { key: "final_balance", label: { es: "Balance final", en: "Final balance" }, format: "currency", highlight: true },
      { key: "total_contributed", label: { es: "Total aportado", en: "Total contributed" }, format: "currency" },
      { key: "total_interest", label: { es: "Interés ganado", en: "Total interest earned" }, format: "currency" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "year",
      xLabelPrefix: { es: "Año ", en: "Yr " },
      series: [
        { key: "balance", label: { es: "Balance total", en: "Total balance" }, color: "#0F766E", area: true },
        { key: "contributed", label: { es: "Capital aportado", en: "Contributed" }, color: "#64748B" },
      ],
    },
    table: {
      arrayKey: "schedule",
      title: { es: "Evolución año por año", en: "Year-by-year schedule" },
      columns: [
        { key: "year", label: { es: "Año", en: "Year" }, format: "integer" },
        { key: "contributed", label: { es: "Aportado", en: "Contributed" }, format: "currency" },
        { key: "interest_earned", label: { es: "Interés acumulado", en: "Interest earned" }, format: "currency" },
        { key: "balance", label: { es: "Balance final", en: "Ending balance" }, format: "currency" },
      ],
    },
    faqs: [
      {
        question: { es: "¿Qué diferencia hay entre interés simple y compuesto?", en: "What is the difference between simple and compound interest?" },
        answer: {
          es: "El interés simple se calcula siempre sobre el capital inicial, mientras que el compuesto suma los intereses de cada periodo al capital para generar nuevos intereses sobre intereses.",
          en: "Simple interest is always calculated only on the initial principal, whereas compound interest adds earned interest back to principal so returns generate additional returns.",
        },
      },
      {
        question: { es: "¿Cómo influye la frecuencia de capitalización?", en: "How does compounding frequency impact returns?" },
        answer: {
          es: "A igual tasa nominal anual, capitalizar mensual o diariamente genera un rendimiento efectivo ligeramente superior que capitalizar una sola vez al año.",
          en: "At the same nominal annual rate, monthly or daily compounding yields a slightly higher effective return than annual compounding.",
        },
      },
      {
        question: { es: "¿Esta calculadora considera impuestos o inflación?", en: "Does this calculator include taxes or inflation?" },
        answer: {
          es: "Calcula el crecimiento nominal bruto exacto. Para descontar impuestos e inflación, utiliza nuestra Calculadora de Retorno Real (Ecuación de Fisher).",
          en: "It computes exact nominal gross growth. To adjust for inflation and taxes, pair it with our Real Return (Fisher) Calculator.",
        },
      },
    ],
    relatedSlugs: ["rule-of-72", "dca", "real-return", "retirement"],
  },
  {
    slug: "investment-return",
    category: "investing",
    title: { es: "Calculadora de ROI y CAGR", en: "ROI & CAGR Investment Return Calculator" },
    shortDescription: {
      es: "Calcula rentabilidad total (ROI), ganancia neta incluyendo dividendos y tasa anualizada (CAGR).",
      en: "Compute total return (ROI), net profit including dividends, and annualized CAGR.",
    },
    seoTitle: {
      es: "Calculadora de ROI y CAGR Online (Rentabilidad Anualizada)",
      en: "ROI & CAGR Calculator Online (Annualized Investment Return)",
    },
    seoDescription: {
      es: "Mide el retorno sobre inversión (ROI) y la tasa de crecimiento anual compuesta (CAGR) incluyendo dividendos recibidos con precisión Decimal.",
      en: "Measure return on investment (ROI) and compound annual growth rate (CAGR) including dividends with deterministic Decimal accuracy.",
    },
    answerSummary: {
      es: "El ROI mide la ganancia porcentual total de una inversión y el CAGR anualiza ese rendimiento para comparar activos con distintos plazos.",
      en: "ROI measures total percentage gain, while CAGR annualizes performance so you can fairly compare investments across different time horizons.",
    },
    formula: "ROI = ((VF + Div − VI) / VI) × 100   |   CAGR = ((VF + Div) / VI)^(1/t) − 1",
    formulaNote: {
      es: "VI es la inversión inicial, VF el valor final, Div los dividendos acumulados y t los años transcurridos.",
      en: "VI is initial investment, VF is final value, Div is total dividends, and t is years elapsed.",
    },
    exampleText: {
      es: "Ejemplo: $5.000 que crecen a $8.200 más $300 en dividendos durante 4 años logran un ROI de +70,00% y un CAGR de +14,19% anual.",
      en: "Example: $5,000 growing to $8,200 plus $300 dividends over 4 years achieves +70.00% ROI and +14.19% CAGR.",
    },
    keywords: "roi cagr rentabilidad retorno inversion ganancia anualizada rendimiento",
    fields: [
      { name: "initial_investment", label: { es: "Inversión inicial", en: "Initial investment" }, type: "decimal", defaultValue: "5000" },
      { name: "final_value", label: { es: "Valor final", en: "Final value" }, type: "decimal", defaultValue: "8200" },
      { name: "years", label: { es: "Plazo (años)", en: "Holding period (years)" }, type: "decimal", defaultValue: "4" },
      { name: "dividends", label: { es: "Dividendos recibidos", en: "Dividends received" }, type: "decimal", defaultValue: "300" },
    ],
    kpis: [
      { key: "roi_percent", label: { es: "ROI total", en: "Total ROI" }, format: "percent", highlight: true },
      { key: "cagr_percent", label: { es: "CAGR anual", en: "Annual CAGR" }, format: "percent", highlight: true },
      { key: "net_profit", label: { es: "Ganancia neta", en: "Net profit" }, format: "currency" },
      { key: "total_final_value", label: { es: "Valor total final", en: "Total final value" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Por qué usar CAGR en lugar de un promedio simple anual?", en: "Why use CAGR instead of simple average annual return?" },
        answer: {
          es: "Dividir el ROI total entre los años ignora la capitalización compuesta y sobreestima el rendimiento anual real. El CAGR refleja la tasa geométrica exacta.",
          en: "Dividing total ROI by years ignores compounding and overstates annual return. CAGR gives the exact geometric growth rate.",
        },
      },
      {
        question: { es: "¿Debo sumar los dividendos al valor final?", en: "Should I include dividends?" },
        answer: {
          es: "Sí. El retorno total (Total Return) incluye tanto la apreciación de precio como los flujos de dividendos o intereses cobrados.",
          en: "Yes. Total return captures both price appreciation and cash distributions received during the holding period.",
        },
      },
      {
        question: { es: "¿Sirve para plazos menores a un año?", en: "Does it work for fractional years?" },
        answer: {
          es: "Sí, puedes ingresar años decimales como 0.5 (6 meses) o 2.5 años; el motor usa exponenciación Decimal exacta.",
          en: "Yes, you can enter fractional years like 0.5 or 2.5; our engine uses pure Decimal exponentiation.",
        },
      },
    ],
    relatedSlugs: ["compound-interest", "real-return", "capital-gains-tax", "dividend"],
  },
  {
    slug: "dividend",
    category: "investing",
    title: { es: "Calculadora de Dividendos y DRIP", en: "Dividend & DRIP Projection Calculator" },
    shortDescription: {
      es: "Proyecta ingresos pasivos por dividendos, Yield on Cost y efecto de reinversión automática (DRIP).",
      en: "Project passive dividend income, Yield on Cost, and automatic dividend reinvestment (DRIP).",
    },
    seoTitle: {
      es: "Calculadora de Dividendos y Reinversión (DRIP) | Yield on Cost",
      en: "Dividend & DRIP Calculator | Yield on Cost Projection",
    },
    seoDescription: {
      es: "Simula ingresos anuales por dividendos, crecimiento del dividendo, Yield on Cost y reinversión automática DRIP año por año.",
      en: "Simulate annual dividend income, dividend growth rate, Yield on Cost, and DRIP compounding year by year.",
    },
    answerSummary: {
      es: "La reinversión de dividendos (DRIP) junto con el crecimiento anual del dividendo eleva progresivamente tu Yield on Cost y tu flujo de caja pasivo.",
      en: "Reinvesting dividends (DRIP) combined with annual dividend growth steadily lifts your Yield on Cost and passive income stream.",
    },
    formula: "Div_t = Portafolio_t × Yield_0 × (1 + g)^(t − 1)   |   YoC = (Div_final / Capital_inicial) × 100",
    formulaNote: {
      es: "g es el crecimiento anual del dividendo; con DRIP activo el dividendo se suma al capital cada año.",
      en: "g is annual dividend growth; with DRIP enabled, each year's dividend is reinvested into portfolio value.",
    },
    exampleText: {
      es: "Ejemplo: $20.000 al 4,2% de yield con 5% de crecimiento anual y DRIP durante 10 años elevan el dividendo anual por encima de $2.100.",
      en: "Example: $20,000 at 4.2% yield with 5% annual dividend growth and DRIP over 10 years grows annual income past $2,100.",
    },
    keywords: "dividendos dividend yield drip ingresos pasivos acciones yield on cost",
    fields: [
      { name: "initial_investment", label: { es: "Capital inicial", en: "Initial investment" }, type: "decimal", defaultValue: "20000" },
      { name: "dividend_yield_percent", label: { es: "Dividend Yield inicial (%)", en: "Initial dividend yield (%)" }, type: "decimal", defaultValue: "4.2" },
      { name: "annual_dividend_growth_percent", label: { es: "Crecimiento anual del dividendo (%)", en: "Annual dividend growth (%)" }, type: "decimal", defaultValue: "5" },
      { name: "years", label: { es: "Años de proyección", en: "Projection years" }, type: "integer", defaultValue: "10" },
      { name: "reinvest_dividends", label: { es: "Reinvertir dividendos (DRIP)", en: "Reinvest dividends (DRIP)" }, type: "boolean", defaultValue: true },
    ],
    kpis: [
      { key: "final_annual_dividend", label: { es: "Dividendo anual final", en: "Final annual dividend" }, format: "currency", highlight: true },
      { key: "total_dividends_received", label: { es: "Dividendos acumulados", en: "Total dividends received" }, format: "currency" },
      { key: "final_portfolio_value", label: { es: "Valor final del portafolio", en: "Final portfolio value" }, format: "currency" },
      { key: "yield_on_cost_percent", label: { es: "Yield on Cost", en: "Yield on Cost" }, format: "percent" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "year",
      xLabelPrefix: { es: "Año ", en: "Yr " },
      series: [
        { key: "annual_dividend", label: { es: "Dividendo anual", en: "Annual dividend" }, color: "#0F766E", area: true },
        { key: "cumulative_dividends", label: { es: "Acumulado", en: "Cumulative" }, color: "#0284C7" },
      ],
    },
    table: {
      arrayKey: "schedule",
      title: { es: "Proyección anual de dividendos", en: "Annual dividend schedule" },
      columns: [
        { key: "year", label: { es: "Año", en: "Year" }, format: "integer" },
        { key: "annual_dividend", label: { es: "Dividendo anual", en: "Annual dividend" }, format: "currency" },
        { key: "cumulative_dividends", label: { es: "Acumulado", en: "Cumulative" }, format: "currency" },
        { key: "portfolio_value", label: { es: "Portafolio", en: "Portfolio" }, format: "currency" },
      ],
    },
    faqs: [
      {
        question: { es: "¿Qué es el Yield on Cost (YoC)?", en: "What is Yield on Cost (YoC)?" },
        answer: {
          es: "Es el dividendo anual actual dividido entre tu inversión original. Mide la rentabilidad en efectivo que genera tu capital inicial con el paso del tiempo.",
          en: "It equals current annual dividend divided by your original cost basis, showing cash yield relative to what you originally invested.",
        },
      },
      {
        question: { es: "¿Qué significa DRIP?", en: "What does DRIP mean?" },
        answer: {
          es: "Dividend Reinvestment Plan: reinvertir automáticamente cada pago de dividendos para comprar más participaciones y acelerar el interés compuesto.",
          en: "Dividend Reinvestment Plan: automatically using cash dividends to buy more shares, accelerating compounding.",
        },
      },
      {
        question: { es: "¿Un dividend yield muy alto siempre es mejor?", en: "Is a very high dividend yield always better?" },
        answer: {
          es: "No necesariamente. Yields excesivos pueden señalar riesgo de recorte del dividendo; suele ser más sano combinar un yield moderado con crecimiento sostenible.",
          en: "Not always. Unusually high yields can signal payout stress; moderate yields with steady dividend growth are often more resilient.",
        },
      },
    ],
    relatedSlugs: ["compound-interest", "fire-number", "rental-yield", "capital-gains-tax"],
  },
  {
    slug: "dca",
    category: "investing",
    title: { es: "Calculadora DCA (Dollar-Cost Averaging)", en: "Dollar-Cost Averaging (DCA) Calculator" },
    shortDescription: {
      es: "Simula compras periódicas fijas ante precios variables y calcula tu costo promedio real por unidad.",
      en: "Simulate recurring fixed-amount buys across varying prices and find your exact average unit cost.",
    },
    seoTitle: {
      es: "Calculadora DCA (Dollar-Cost Averaging) Online | Acciones y Cripto",
      en: "Dollar-Cost Averaging (DCA) Calculator | Stocks, ETFs & Crypto",
    },
    seoDescription: {
      es: "Calcula unidades acumuladas, precio promedio ponderado y retorno de una estrategia DCA con aportes periódicos en acciones, ETFs o Bitcoin.",
      en: "Calculate accumulated units, weighted average cost, and ROI for a Dollar-Cost Averaging strategy in stocks, ETFs, or crypto.",
    },
    answerSummary: {
      es: "El Dollar-Cost Averaging invierte un monto fijo en cada periodo, comprando más unidades cuando el precio baja y reduciendo el riesgo de entrar en un mal momento.",
      en: "Dollar-Cost Averaging invests a fixed amount each period, purchasing more units at lower prices and reducing market-timing risk.",
    },
    formula: "Unidades_i = Aporte / Precio_i   |   Costo Promedio = Total Invertido / Σ Unidades_i",
    formulaNote: {
      es: "Ingresa la serie de precios históricos o proyectados separados por coma para simular cada compra.",
      en: "Enter comma-separated historical or projected prices to simulate each periodic purchase.",
    },
    exampleText: {
      es: "Ejemplo: aportar $500 en 6 periodos con precios 100, 95, 105, 110, 102 y 118 logra un costo promedio de $104,45 y un ROI positivo de +12,97%.",
      en: "Example: investing $500 across prices 100, 95, 105, 110, 102, 118 achieves a $104.45 average cost and +12.97% ROI.",
    },
    keywords: "dca dollar cost averaging compras periodicas bitcoin etf precio promedio",
    fields: [
      { name: "contribution_per_period", label: { es: "Aporte por periodo", en: "Contribution per period" }, type: "decimal", defaultValue: "500" },
      {
        name: "prices",
        label: { es: "Precios por periodo (separados por coma)", en: "Prices per period (comma-separated)" },
        type: "csv_decimals",
        defaultValue: "100, 95, 105, 110, 102, 118",
      },
    ],
    kpis: [
      { key: "final_value", label: { es: "Valor final", en: "Final value" }, format: "currency", highlight: true },
      { key: "total_invested", label: { es: "Total invertido", en: "Total invested" }, format: "currency" },
      { key: "average_cost", label: { es: "Costo promedio", en: "Average cost" }, format: "decimal" },
      { key: "roi_percent", label: { es: "ROI", en: "ROI" }, format: "percent" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "period",
      xLabelPrefix: { es: "P", en: "P" },
      series: [
        { key: "portfolio_value", label: { es: "Valor portafolio", en: "Portfolio value" }, color: "#0F766E", area: true },
      ],
    },
    table: {
      arrayKey: "schedule",
      title: { es: "Detalle por periodo DCA", en: "Period-by-period DCA log" },
      columns: [
        { key: "period", label: { es: "Periodo", en: "Period" }, format: "integer" },
        { key: "price", label: { es: "Precio", en: "Price" }, format: "decimal" },
        { key: "units_bought", label: { es: "Unidades", en: "Units" }, format: "decimal" },
        { key: "average_cost", label: { es: "Costo prom.", en: "Avg cost" }, format: "decimal" },
        { key: "portfolio_value", label: { es: "Valor", en: "Value" }, format: "currency" },
      ],
    },
    faqs: [
      {
        question: { es: "¿El DCA funciona con fracciones de Bitcoin o ETFs?", en: "Does DCA support fractional crypto or shares?" },
        answer: {
          es: "Sí, calcula hasta 8 decimales exactos (0.00000001) para activos fraccionados como BTC, ETH o acciones fraccionarias.",
          en: "Yes, it preserves up to 8 decimal places (0.00000001) for Bitcoin, Ethereum, and fractional shares.",
        },
      },
      {
        question: { es: "¿Por qué el costo promedio DCA es menor que el promedio aritmético de precios?", en: "Why is DCA average cost lower than simple average price?" },
        answer: {
          es: "Porque con el mismo dinero compras más unidades cuando el precio está barato y menos cuando está caro (media armónica).",
          en: "Because the same dollar amount buys more units when prices dip and fewer at peaks (harmonic mean).",
        },
      },
      {
        question: { es: "¿Qué frecuencia conviene usar en DCA?", en: "Which DCA cadence works best?" },
        answer: {
          es: "Lo más práctico suele ser alinear el aporte con tu ciclo de ingresos (quincenal o mensual) para mantener constancia y evitar comisiones excesivas.",
          en: "Aligning deposits with your paycheck (biweekly or monthly) maximizes consistency while keeping transaction fees low.",
        },
      },
    ],
    relatedSlugs: ["stock-average-price", "compound-interest", "crypto-profit", "portfolio-rebalance"],
  },
  {
    slug: "real-return",
    category: "investing",
    title: { es: "Calculadora de Retorno Real (Ecuación de Fisher)", en: "Real Return Calculator (After Tax & Inflation)" },
    shortDescription: {
      es: "Calcula tu rentabilidad real descontando tanto impuestos sobre rendimientos como inflación anual.",
      en: "Compute true purchasing-power return after both investment taxes and annual inflation.",
    },
    seoTitle: {
      es: "Calculadora de Retorno Real (Impuestos + Inflación) | Ecuación de Fisher",
      en: "Real Rate of Return Calculator (Taxes + Inflation) | Fisher Equation",
    },
    seoDescription: {
      es: "Descubre cuánto ganas realmente después de impuestos e inflación usando la Ecuación de Fisher exacta.",
      en: "Find out what your investment truly earns after taxes and inflation using the exact Fisher equation.",
    },
    answerSummary: {
      es: "La Ecuación de Fisher revela el aumento real de poder adquisitivo de tu inversión una vez descontados impuestos e inflación.",
      en: "The Fisher equation reveals true purchasing-power growth after accounting for taxes and inflation.",
    },
    formula: "r_real = [(1 + r_nom × (1 − tax)) / (1 + π)] − 1",
    formulaNote: {
      es: "Donde r_nom es el rendimiento nominal, tax la tasa impositiva sobre ganancias y π la inflación anual.",
      en: "Where r_nom is nominal return, tax is tax rate on returns, and π is annual inflation.",
    },
    exampleText: {
      es: "Ejemplo: un 10% nominal con 15% de impuestos y 3% de inflación entrega un 8,50% neto nominal y un +5,34% real anual.",
      en: "Example: 10% nominal return with 15% tax and 3% inflation delivers 8.50% after-tax nominal and +5.34% real return.",
    },
    keywords: "retorno real fisher inflacion impuestos rendimiento neto poder adquisitivo",
    fields: [
      { name: "nominal_return_percent", label: { es: "Retorno nominal anual (%)", en: "Nominal annual return (%)" }, type: "decimal", defaultValue: "10" },
      { name: "inflation_percent", label: { es: "Inflación anual (%)", en: "Annual inflation (%)" }, type: "decimal", defaultValue: "3" },
      { name: "tax_rate_percent", label: { es: "Impuesto sobre ganancias (%)", en: "Tax rate on returns (%)" }, type: "decimal", defaultValue: "15" },
      { name: "initial_investment", label: { es: "Inversión inicial", en: "Initial investment" }, type: "decimal", defaultValue: "10000" },
      { name: "years", label: { es: "Horizonte (años)", en: "Horizon (years)" }, type: "integer", defaultValue: "10" },
    ],
    kpis: [
      { key: "real_return_percent", label: { es: "Retorno real anual", en: "Annual real return" }, format: "percent", highlight: true },
      { key: "after_tax_nominal_return_percent", label: { es: "Nominal tras impuestos", en: "After-tax nominal" }, format: "percent" },
      { key: "real_final_value", label: { es: "Valor real final", en: "Real final value" }, format: "currency", highlight: true },
      { key: "nominal_final_value", label: { es: "Valor nominal bruto", en: "Nominal gross value" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Por qué no basta con restar la inflación al rendimiento?", en: "Why not simply subtract inflation from nominal return?" },
        answer: {
          es: "La resta simple es solo una aproximación para tasas muy bajas. Con inflaciones altas o plazos largos, la fórmula exacta (1+r)/(1+π)−1 evita distorsiones.",
          en: "Simple subtraction is only a rough shortcut for low rates. For higher inflation or longer horizons, (1+r)/(1+π)−1 is exact.",
        },
      },
      {
        question: { es: "¿Qué significa un retorno real negativo?", en: "What does a negative real return mean?" },
        answer: {
          es: "Aunque el saldo en tu cuenta crezca en dinero nominal, podrás comprar menos bienes y servicios que al inicio porque la inflación superó tu ganancia neta.",
          en: "Even if your nominal balance grows, your purchasing power declined because inflation outpaced your after-tax return.",
        },
      },
      {
        question: { es: "¿Aplica a CDTs y cuentas remuneradas?", en: "Does this apply to CDs and savings accounts?" },
        answer: {
          es: "Sí, es especialmente útil para comparar cuentas de ahorro o CDTs frente a la inflación anual del país.",
          en: "Yes, it is ideal for comparing CDs, T-bills, and high-yield savings accounts against CPI inflation.",
        },
      },
    ],
    relatedSlugs: ["inflation", "cd-fixed-deposit", "compound-interest", "capital-gains-tax"],
  },
  {
    slug: "rule-of-72",
    category: "investing",
    title: { es: "Calculadora Regla del 72 (Tiempo para Duplicar)", en: "Rule of 72 & Doubling Time Calculator" },
    shortDescription: {
      es: "Calcula en cuántos años se duplica o triplica tu dinero comparando la Regla del 72 con el logaritmo exacto.",
      en: "Find how many years it takes to double or triple capital comparing Rule of 72 vs. exact logarithm.",
    },
    seoTitle: {
      es: "Calculadora de la Regla del 72 Online | Cuándo se Duplica tu Dinero",
      en: "Rule of 72 Calculator Online | Exact Doubling & Tripling Time",
    },
    seoDescription: {
      es: "Calcula al instante cuántos años tarda en duplicarse o triplicarse tu inversión usando la Regla del 72 y la fórmula logarítmica exacta.",
      en: "Instantly compute how many years it takes to double or triple your money using both Rule of 72 and exact logarithmic math.",
    },
    answerSummary: {
      es: "La Regla del 72 estima los años para duplicar tu capital dividiendo 72 entre la tasa anual; aquí te mostramos además el cálculo logarítmico exacto.",
      en: "The Rule of 72 estimates doubling time by dividing 72 by annual return; this tool also computes the exact logarithmic doubling and tripling time.",
    },
    formula: "Años_72 = 72 / r%   |   Años_exactos = ln(2) / ln(1 + r)",
    formulaNote: {
      es: "La aproximación de 72 es muy precisa entre 6% y 10% anual y se separa gradualmente en tasas muy altas.",
      en: "The 72 shortcut is closest around 6%–10% annual return and diverges gradually at higher rates.",
    },
    exampleText: {
      es: "Ejemplo: al 8% anual, la Regla del 72 da 9,00 años y el cálculo exacto ln(2)/ln(1.08) da 9,01 años (diferencia de solo 0,01 años).",
      en: "Example: at 8% annual return, Rule of 72 gives 9.00 years and exact ln(2)/ln(1.08) gives 9.01 years.",
    },
    keywords: "regla del 72 rule of 72 duplicar dinero tiempo duplicar inversion interes compuesto",
    fields: [
      { name: "annual_rate_percent", label: { es: "Tasa de retorno anual (%)", en: "Annual return rate (%)" }, type: "decimal", defaultValue: "8" },
      { name: "initial_amount", label: { es: "Capital inicial", en: "Initial capital" }, type: "decimal", defaultValue: "10000" },
    ],
    kpis: [
      { key: "exact_doubling_years", label: { es: "Años exactos (×2)", en: "Exact doubling time" }, format: "years", highlight: true },
      { key: "rule_of_72_years", label: { es: "Aproximación Regla 72", en: "Rule of 72 estimate" }, format: "years" },
      { key: "tripling_years", label: { es: "Años para triplicar (×3)", en: "Tripling time (×3)" }, format: "years" },
      { key: "doubled_amount", label: { es: "Capital duplicado", en: "Doubled amount" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Cuándo es más precisa la Regla del 72?", en: "When is the Rule of 72 most accurate?" },
        answer: {
          es: "Su máxima precisión ocurre alrededor del 8% anual. Para tasas mayores al 15% conviene usar la fórmula logarítmica exacta que mostramos arriba.",
          en: "It is most accurate near 8% annual compounding. Above 15%, rely on the exact logarithmic result displayed alongside it.",
        },
      },
      {
        question: { es: "¿Sirve también para estimar el efecto de la inflación?", en: "Can it estimate inflation erosion too?" },
        answer: {
          es: "Sí: divide 72 entre la tasa de inflación anual para saber en cuántos años tu dinero perdería la mitad de su poder adquisitivo.",
          en: "Yes: divide 72 by annual inflation to estimate how many years it takes for purchasing power to be cut in half.",
        },
      },
      {
        question: { es: "¿Por qué se usa 72 y no 70 o 69.3?", en: "Why 72 instead of 70 or 69.3?" },
        answer: {
          es: "72 tiene muchos divisores exactos (2, 3, 4, 6, 8, 9, 12) y compensa el capitalizado anual discreto frente al continuo (ln(2) ≈ 69.3%).",
          en: "72 is easily divisible by 2, 3, 4, 6, 8, 9, and 12, and naturally adjusts for discrete annual compounding over continuous ln(2) ≈ 69.3%.",
        },
      },
    ],
    relatedSlugs: ["compound-interest", "investment-return", "inflation", "fire-number"],
  },
  {
    slug: "cd-fixed-deposit",
    category: "investing",
    title: { es: "Simulador de CDT / Depósito a Plazo Fijo", en: "CD & Fixed Deposit Calculator" },
    shortDescription: {
      es: "Calcula intereses brutos, retención en la fuente, ganancia neta y tasa EA neta de un CDT o plazo fijo.",
      en: "Compute gross interest, withholding tax, net payout, and net effective annual rate on CDs or term deposits.",
    },
    seoTitle: {
      es: "Simulador de CDT y Plazo Fijo Online (Con Retención en la Fuente)",
      en: "CD & Fixed Term Deposit Calculator (With Tax Withholding)",
    },
    seoDescription: {
      es: "Simula cuánto rinde un CDT o certificado de depósito a 30, 90, 180 o 365 días en tasa Efectivo Anual (EA) descontando retención en la fuente.",
      en: "Simulate CD and fixed term deposit earnings for 30, 90, 180, or 365 days using effective annual rate (EAR) after withholding taxes.",
    },
    answerSummary: {
      es: "Calcula el rendimiento exacto de un CDT o depósito a plazo usando tasa Efectivo Anual (EA), base 365 o 360 días y retención sobre intereses.",
      en: "Computes exact CD / fixed-deposit payout using Effective Annual Rate (EAR), 365 or 360 day-count basis, and interest tax withholding.",
    },
    formula: "Interés_Bruto = P × [(1 + EA)^(días/base) − 1]   |   Neto = P + Interés_Bruto × (1 − retención)",
    formulaNote: {
      es: "En Colombia la retención en la fuente habitual sobre rendimientos financieros de CDT es del 4%.",
      en: "Adjust withholding tax to match your local jurisdiction (e.g., 4% in Colombia or your marginal bracket elsewhere).",
    },
    exampleText: {
      es: "Ejemplo: $10.000.000 en un CDT al 10% EA a 365 días con 4% de retención dejan $960.000 netos ($10.960.000 al vencimiento).",
      en: "Example: $10,000,000 in a 10% EAR 365-day CD with 4% withholding yields $960,000 net ($10,960,000 at maturity).",
    },
    keywords: "cdt plazo fijo certificado deposito retencion fuente tasa ea simulador cdt colombia",
    fields: [
      { name: "principal", label: { es: "Monto invertido", en: "Deposit amount" }, type: "decimal", defaultValue: "10000000" },
      { name: "annual_effective_rate_percent", label: { es: "Tasa Efectivo Anual — EA (%)", en: "Effective annual rate — EAR (%)" }, type: "decimal", defaultValue: "10.5" },
      { name: "term_days", label: { es: "Plazo (días)", en: "Term (days)" }, type: "integer", defaultValue: "180" },
      { name: "withholding_tax_percent", label: { es: "Retención en la fuente / impuesto (%)", en: "Withholding tax (%)" }, type: "decimal", defaultValue: "4" },
      {
        name: "day_count_basis",
        label: { es: "Base de días", en: "Day-count basis" },
        type: "select",
        defaultValue: "365",
        options: [
          { value: "365", label: { es: "365 días (estándar)", en: "365 days (standard)" } },
          { value: "360", label: { es: "360 días (comercial)", en: "360 days (commercial)" } },
        ],
      },
    ],
    kpis: [
      { key: "final_net_amount", label: { es: "Total neto al vencimiento", en: "Final net payout" }, format: "currency", highlight: true },
      { key: "net_interest", label: { es: "Ganancia neta", en: "Net interest" }, format: "currency", highlight: true },
      { key: "gross_interest", label: { es: "Interés bruto", en: "Gross interest" }, format: "currency" },
      { key: "tax_withheld", label: { es: "Retención descontada", en: "Tax withheld" }, format: "currency" },
      { key: "net_effective_annual_rate_percent", label: { es: "Tasa EA neta", en: "Net EAR" }, format: "percent" },
    ],
    faqs: [
      {
        question: { es: "¿Cómo se calcula un CDT a menos de un año (ej. 90 o 180 días)?", en: "How is a sub-1-year CD calculated?" },
        answer: {
          es: "Como la tasa está en Efectivo Anual (EA), se capitaliza de forma exponencial usando (1 + EA)^(días/365) − 1, no dividiendo linealmente entre 2 o 4.",
          en: "Because the quote is an Effective Annual Rate, sub-year returns compound exponentially as (1 + EAR)^(days/365) − 1.",
        },
      },
      {
        question: { es: "¿La retención en la fuente aplica al capital o solo a los intereses?", en: "Does withholding tax apply to principal or interest?" },
        answer: {
          es: "Únicamente sobre los intereses generados, nunca sobre el capital que depositaste originalmente.",
          en: "It applies solely to earned interest, never to your original principal deposit.",
        },
      },
      {
        question: { es: "¿Cuándo conviene elegir base 360 vs. 365?", en: "When should I pick 360 vs. 365 day count?" },
        answer: {
          es: "La mayoría de bancos y entidades utilizan base 365; algunos contratos comerciales antiguos emplean base 360 (30 días por mes).",
          en: "Most modern banks quote on a 365-day calendar basis; some legacy commercial certificates use a 360-day convention.",
        },
      },
    ],
    relatedSlugs: ["ear-apr-converter", "real-return", "compound-interest", "emergency-fund"],
  },
  {
    slug: "portfolio-rebalance",
    category: "investing",
    title: { es: "Calculadora de Rebalanceo de Portafolio", en: "Portfolio Rebalancing Calculator" },
    shortDescription: {
      es: "Calcula cuánto comprar o vender de cada activo para volver a tus pesos objetivo (con o sin aporte nuevo).",
      en: "Find exact buy or sell amounts per holding to restore target weights, with or without fresh cash.",
    },
    seoTitle: {
      es: "Calculadora de Rebalanceo de Portafolio Online (Acciones, ETFs y Cripto)",
      en: "Portfolio Rebalancing Calculator Online (Exact Buy/Sell Amounts)",
    },
    seoDescription: {
      es: "Rebalancea tu cartera de inversión al instante calculando órdenes exactas de compra y venta según pesos objetivo y nuevos aportes.",
      en: "Rebalance your investment portfolio instantly with exact buy and sell amounts by target weights and optional new cash deposits.",
    },
    answerSummary: {
      es: "El rebalanceo devuelve tu portafolio a su distribución de riesgo objetivo vendiendo activos sobreponderados o dirigiendo nuevos aportes a los rezagados.",
      en: "Rebalancing restores your target risk allocation by trimming overweight holdings or directing fresh contributions into underweight ones.",
    },
    formula: "Orden_i = [(Valor_Actual_Total + Aporte_Nuevo) × Peso_Objetivo_i] − Valor_Actual_i",
    formulaNote: {
      es: "La suma de los porcentajes objetivo debe ser exactamente 100%.",
      en: "Target allocation percentages across all holdings must sum to 100%.",
    },
    exampleText: {
      es: "Ejemplo: $7.000 en SPY (objetivo 60%) y $3.000 en BND (objetivo 40%) más $1.000 nuevos requieren vender $400 de SPY y comprar $1.400 de BND.",
      en: "Example: $7,000 in SPY (60% target) and $3,000 in BND (40% target) plus $1,000 new cash means selling $400 SPY and buying $1,400 BND.",
    },
    keywords: "rebalanceo portafolio cartera pesos objetivo asset allocation comprar vender",
    fields: [
      { name: "new_contribution", label: { es: "Nuevo aporte en efectivo (opcional)", en: "New cash contribution (optional)" }, type: "decimal", defaultValue: "1000" },
      {
        name: "holdings",
        label: { es: "Activos del portafolio (pesos deben sumar 100%)", en: "Portfolio holdings (targets must sum to 100%)" },
        type: "list_objects",
        defaultValue: [
          { name: "SPY (S&P 500)", current_value: "7000", target_percent: "60" },
          { name: "BND (Bonos)", current_value: "2000", target_percent: "30" },
          { name: "BTC (Cripto)", current_value: "1000", target_percent: "10" },
        ],
        listFields: [
          { name: "name", label: { es: "Activo", en: "Asset" }, type: "text", defaultValue: "ETF" },
          { name: "current_value", label: { es: "Valor actual", en: "Current value" }, type: "decimal", defaultValue: "1000" },
          { name: "target_percent", label: { es: "Objetivo (%)", en: "Target (%)" }, type: "decimal", defaultValue: "0" },
        ],
      },
    ],
    kpis: [
      { key: "current_total_value", label: { es: "Portafolio actual", en: "Current total" }, format: "currency" },
      { key: "new_total_value", label: { es: "Nuevo valor total", en: "New total value" }, format: "currency", highlight: true },
      { key: "total_to_buy", label: { es: "Total a comprar", en: "Total to buy" }, format: "currency" },
      { key: "total_to_sell", label: { es: "Total a vender", en: "Total to sell" }, format: "currency" },
    ],
    table: {
      arrayKey: "actions",
      title: { es: "Plan exacto de rebalanceo", en: "Exact rebalancing plan" },
      columns: [
        { key: "name", label: { es: "Activo", en: "Asset" }, format: "text" },
        { key: "current_percent", label: { es: "Peso actual", en: "Current %" }, format: "percent" },
        { key: "target_percent", label: { es: "Objetivo", en: "Target %" }, format: "percent" },
        { key: "target_value", label: { es: "Valor objetivo", en: "Target value" }, format: "currency" },
        { key: "trade_amount", label: { es: "Ajuste (+/-)", en: "Trade (+/-)" }, format: "currency" },
        { key: "action", label: { es: "Acción", en: "Action" }, format: "text" },
      ],
    },
    faqs: [
      {
        question: { es: "¿Cada cuánto conviene rebalancear un portafolio?", en: "How often should you rebalance a portfolio?" },
        answer: {
          es: "La mayoría de inversores rebalancean semestral o anualmente, o cuando algún activo se desvía más de ±5 puntos porcentuales de su peso objetivo.",
          en: "Most investors rebalance semi-annually, annually, or whenever an asset drifts more than ±5 percentage points from target.",
        },
      },
      {
        question: { es: "¿Cómo rebalancear sin generar impuestos por ventas?", en: "How can I rebalance without triggering capital gains tax?" },
        answer: {
          es: "Introduce el monto de tus nuevos aportes mensuales en el campo de efectivo: el dinero nuevo se dirige prioritariamente a los activos infraponderados.",
          en: "Enter your recurring deposit in the new cash field so fresh inflows buy underweight assets instead of selling winners.",
        },
      },
      {
        question: { es: "¿Qué pasa si los porcentajes no suman 100%?", en: "What if target percentages do not sum to 100%?" },
        answer: {
          es: "El validador del servidor garantiza que la suma sea 100% para evitar asignaciones incompletas o montos sobrantes.",
          en: "Backend validation enforces a 100% sum so every dollar in the portfolio is explicitly allocated.",
        },
      },
    ],
    relatedSlugs: ["dca", "stock-average-price", "net-worth", "capital-gains-tax"],
  },

  // ==================== 2. CREDIT, RATES & DEBT (6) ====================
  {
    slug: "loan",
    category: "credit",
    title: { es: "Calculadora de Préstamos y Amortización", en: "Loan Amortization Calculator" },
    shortDescription: {
      es: "Calcula cuota mensual fija (sistema francés), intereses totales y tabla completa de amortización.",
      en: "Calculate fixed monthly payment, total interest cost, and full amortization schedule.",
    },
    seoTitle: {
      es: "Calculadora de Préstamos Personales con Tabla de Amortización",
      en: "Loan Payment & Amortization Schedule Calculator Online",
    },
    seoDescription: {
      es: "Simula la cuota fija mensual, intereses totales y cuadro de amortización mes a mes de cualquier préstamo personal o bancario.",
      en: "Simulate fixed monthly payment, total interest, and month-by-month amortization schedule for any personal or bank loan.",
    },
    answerSummary: {
      es: "Usa el sistema francés de cuota fija para calcular cuánto pagarás cada mes y qué fracción amortiza capital frente a intereses.",
      en: "Uses standard level-payment amortization to show exact monthly payment and the principal vs. interest split every month.",
    },
    formula: "Cuota = P × [i(1 + i)^n] / [(1 + i)^n − 1]",
    formulaNote: {
      es: "Donde P es el monto prestado, i la tasa mensual (tasa anual / 12) y n el número de cuotas.",
      en: "Where P is principal borrowed, i is monthly interest rate (annual rate / 12), and n is total monthly payments.",
    },
    exampleText: {
      es: "Ejemplo: $25.000 al 9,5% anual en 60 cuotas generan una cuota fija de $525,05 y $6.502,79 en intereses totales.",
      en: "Example: $25,000 at 9.5% APR over 60 months equals $525.05/month and $6,502.79 total interest.",
    },
    keywords: "prestamo credito cuota mensual amortizacion sistema frances intereses",
    fields: [
      { name: "principal", label: { es: "Monto del préstamo", en: "Loan amount" }, type: "decimal", defaultValue: "25000" },
      { name: "annual_rate_percent", label: { es: "Tasa anual (%)", en: "Annual rate (%)" }, type: "decimal", defaultValue: "9.5" },
      { name: "term_months", label: { es: "Plazo (meses)", en: "Term (months)" }, type: "integer", defaultValue: "60" },
    ],
    kpis: [
      { key: "monthly_payment", label: { es: "Cuota mensual", en: "Monthly payment" }, format: "currency", highlight: true },
      { key: "total_payment", label: { es: "Total pagado", en: "Total paid" }, format: "currency" },
      { key: "total_interest", label: { es: "Intereses totales", en: "Total interest" }, format: "currency" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "month",
      xLabelPrefix: { es: "M", en: "M" },
      series: [
        { key: "remaining_balance", label: { es: "Saldo pendiente", en: "Remaining balance" }, color: "#0F766E", area: true },
      ],
    },
    table: {
      arrayKey: "schedule",
      title: { es: "Tabla de amortización mensual", en: "Monthly amortization schedule" },
      columns: [
        { key: "month", label: { es: "Mes", en: "Month" }, format: "integer" },
        { key: "payment", label: { es: "Cuota", en: "Payment" }, format: "currency" },
        { key: "principal", label: { es: "Capital", en: "Principal" }, format: "currency" },
        { key: "interest", label: { es: "Interés", en: "Interest" }, format: "currency" },
        { key: "remaining_balance", label: { es: "Saldo", en: "Balance" }, format: "currency" },
      ],
    },
    faqs: [
      {
        question: { es: "¿Por qué al principio se paga más interés que capital?", en: "Why do early loan payments go mostly toward interest?" },
        answer: {
          es: "En el sistema francés los intereses se calculan cada mes sobre el saldo pendiente. Al inicio el saldo es máximo, por eso la porción de interés es mayor y va bajando cada mes.",
          en: "Interest accrues monthly on the remaining principal. Because balance is highest at the start, interest takes a larger share early on.",
        },
      },
      {
        question: { es: "¿Qué pasa si la tasa de interés es 0%?", en: "What if the interest rate is 0%?" },
        answer: {
          es: "La calculadora soporta 0% exacto: divide el monto entre el plazo en meses sin generar intereses.",
          en: "The calculator handles 0% exactly by dividing principal evenly across the term with zero interest.",
        },
      },
      {
        question: { es: "¿Cómo comparo dos ofertas bancarias distintas?", en: "How can I compare two competing loan offers?" },
        answer: {
          es: "Usa nuestra Calculadora Comparador de Préstamos para contrastar tasas, plazos y comisiones de apertura lado a lado.",
          en: "Use our Loan Comparison Calculator to compare APRs, terms, and origination fees side by side.",
        },
      },
    ],
    relatedSlugs: ["loan-comparison", "auto-loan", "credit-card-payoff", "ear-apr-converter"],
  },
  {
    slug: "credit-card-payoff",
    category: "credit",
    title: { es: "Calculadora de Pago de Tarjeta de Crédito", en: "Credit Card Payoff Calculator" },
    shortDescription: {
      es: "Descubre cuántos meses tardarás en liquidar tu tarjeta, cuánto pagarás en intereses y si tu cuota alcanza.",
      en: "See how many months it takes to eliminate credit card debt, total interest cost, and minimum payment threshold.",
    },
    seoTitle: {
      es: "Calculadora de Pago de Tarjeta de Crédito Online | Meses e Intereses",
      en: "Credit Card Payoff Calculator | Months to Debt-Free & Interest Cost",
    },
    seoDescription: {
      es: "Calcula cuánto tiempo tardarás en pagar tu tarjeta de crédito según tu abono mensual y descubre cuánto te cuesta en intereses.",
      en: "Calculate how long it will take to pay off your credit card balance with your monthly payment and see total interest charges.",
    },
    answerSummary: {
      es: "Muestra el tiempo exacto hasta saldo $0 en tu tarjeta de crédito y advierte si tu abono mensual es menor al interés generado cada mes.",
      en: "Calculates exact months to a $0 credit card balance and flags when a monthly payment does not cover monthly interest.",
    },
    formula: "Saldo_m = Saldo_{m-1} × (1 + APR/12) − Pago_Mensual",
    formulaNote: {
      es: "Si el pago mensual no supera el interés del primer mes, la deuda nunca disminuye; aumenta la cuota por encima del mínimo requerido.",
      en: "If your monthly payment does not exceed first-month interest, the balance will never shrink.",
    },
    exampleText: {
      es: "Ejemplo: un saldo de $3.000 al 18% anual pagando $200/mes se liquida en 18 meses con $451,48 de intereses.",
      en: "Example: a $3,000 balance at 18% APR with $200/month payments pays off in 18 months with $451.48 total interest.",
    },
    keywords: "tarjeta de credito pagar deuda intereses cuotas credit card payoff apr",
    fields: [
      { name: "balance", label: { es: "Saldo actual de la tarjeta", en: "Current card balance" }, type: "decimal", defaultValue: "3000" },
      { name: "annual_rate_percent", label: { es: "Tasa anual (APR %)", en: "Annual rate (APR %)" }, type: "decimal", defaultValue: "24" },
      { name: "monthly_payment", label: { es: "Pago mensual planeado", en: "Planned monthly payment" }, type: "decimal", defaultValue: "200" },
    ],
    kpis: [
      { key: "months_to_payoff", label: { es: "Meses para liquidar", en: "Months to payoff" }, format: "months", highlight: true },
      { key: "total_interest", label: { es: "Intereses totales", en: "Total interest" }, format: "currency", highlight: true },
      { key: "total_paid", label: { es: "Total desembolsado", en: "Total paid" }, format: "currency" },
      { key: "can_pay_off", label: { es: "¿Pago suficiente?", en: "Covers interest?" }, format: "boolean" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "month",
      xLabelPrefix: { es: "M", en: "M" },
      series: [
        { key: "remaining_balance", label: { es: "Saldo restante", en: "Remaining balance" }, color: "#DC2626", area: true },
      ],
    },
    faqs: [
      {
        question: { es: "¿Por qué pagar solo el mínimo en una tarjeta es tan costoso?", en: "Why is paying only the minimum so expensive?" },
        answer: {
          es: "Con tasas del 20% al 35% anual, el pago mínimo cubre casi solo intereses, alargando la deuda años y duplicando el monto original.",
          en: "At 20%–35% APR, minimum payments barely reduce principal, stretching repayment for years and multiplying total interest.",
        },
      },
      {
        question: { es: "¿Si tengo varias tarjetas, cuál debo pagar primero?", en: "If I have multiple cards, which should I pay first?" },
        answer: {
          es: "Usa nuestra Calculadora Avalancha vs. Bola de Nieve para comparar exactamente cuánto ahorras atacando primero la tasa más alta.",
          en: "Use our Debt Payoff (Avalanche vs. Snowball) calculator to see the exact interest saved by targeting the highest APR first.",
        },
      },
      {
        question: { es: "¿Debo ingresar tasa EA o nominal mensual?", en: "Should I enter APR or EAR?" },
        answer: {
          es: "Ingresa la tasa nominal anual (APR). Si tu banco te da la tasa Efectivo Anual (EA), conviértela primero con nuestro Conversor EA/APR.",
          en: "Enter annual nominal APR. If your bank quotes Effective Annual Rate (EAR), convert it first with our EAR/APR Converter.",
        },
      },
    ],
    relatedSlugs: ["debt-payoff", "ear-apr-converter", "loan", "budget-50-30-20"],
  },
  {
    slug: "auto-loan",
    category: "credit",
    title: { es: "Calculadora de Crédito Vehicular (Auto Loan)", en: "Auto Loan Calculator" },
    shortDescription: {
      es: "Calcula cuota mensual, impuestos, monto financiado y costo total de comprar carro con cuota inicial o retoma.",
      en: "Compute monthly car payment, sales tax, net financed amount, and total vehicle cost with trade-in.",
    },
    seoTitle: {
      es: "Calculadora de Crédito de Carro / Vehículo Online",
      en: "Auto Loan & Car Payment Calculator Online",
    },
    seoDescription: {
      es: "Simula tu crédito vehicular incluyendo cuota inicial, vehículo en parte de pago (retoma), impuestos y tasa anual.",
      en: "Simulate your car loan including down payment, trade-in allowance, sales tax, APR, and loan term.",
    },
    answerSummary: {
      es: "Determina el monto real a financiar tras cuota inicial, retoma e impuestos, junto con la cuota mensual exacta y el costo total del vehículo.",
      en: "Calculates exact financed principal after down payment, trade-in, and sales tax, plus monthly payment and total vehicle cost.",
    },
    formula: "Financiado = Precio + Impuestos − Cuota_Inicial − Retoma",
    formulaNote: {
      es: "Los impuestos sobre ventas se calculan sobre el precio menos el valor de retoma (trade-in).",
      en: "Sales tax is applied to vehicle price net of trade-in value.",
    },
    exampleText: {
      es: "Ejemplo: vehículo de $30.000 con $5.000 de inicial, 0% impuesto, 7,5% anual a 60 meses → cuota de $500,95/mes.",
      en: "Example: $30,000 car with $5,000 down at 7.5% APR for 60 months results in a $500.95 monthly payment.",
    },
    keywords: "credito vehicular auto loan carro financiamiento cuota inicial retoma",
    fields: [
      { name: "vehicle_price", label: { es: "Precio del vehículo", en: "Vehicle price" }, type: "decimal", defaultValue: "30000" },
      { name: "down_payment", label: { es: "Cuota inicial", en: "Down payment" }, type: "decimal", defaultValue: "5000" },
      { name: "trade_in_value", label: { es: "Valor de retoma (trade-in)", en: "Trade-in value" }, type: "decimal", defaultValue: "0" },
      { name: "sales_tax_percent", label: { es: "Impuesto / matrícula (%)", en: "Sales tax (%)" }, type: "decimal", defaultValue: "0" },
      { name: "annual_rate_percent", label: { es: "Tasa anual (%)", en: "Annual APR (%)" }, type: "decimal", defaultValue: "8.5" },
      { name: "term_months", label: { es: "Plazo (meses)", en: "Term (months)" }, type: "integer", defaultValue: "60" },
    ],
    kpis: [
      { key: "monthly_payment", label: { es: "Cuota mensual", en: "Monthly payment" }, format: "currency", highlight: true },
      { key: "loan_amount", label: { es: "Monto financiado", en: "Loan amount" }, format: "currency" },
      { key: "total_interest", label: { es: "Intereses totales", en: "Total interest" }, format: "currency" },
      { key: "total_vehicle_cost", label: { es: "Costo total del vehículo", en: "Total vehicle cost" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Qué cuota inicial se recomienda para comprar vehículo?", en: "What down payment is recommended for a car loan?" },
        answer: {
          es: "La regla 20/4/10 sugiere al menos 20% de inicial, plazo máximo de 4 años y que cuota + seguro no superen el 10% del ingreso mensual.",
          en: "The 20/4/10 rule suggests at least 20% down, a term of 4 years or less, and total car costs under 10% of monthly income.",
        },
      },
      {
        question: { es: "¿Cómo reduce el plazo los intereses totales?", en: "How does a shorter term affect total interest?" },
        answer: {
          es: "Pasar de 72 a 48 meses aumenta la cuota mensual pero suele ahorrar entre 30% y 40% en intereses totales y evita quedar con deuda mayor al valor del carro.",
          en: "Shortening from 72 to 48 months raises the monthly payment slightly but typically cuts total interest by 30%–40%.",
        },
      },
      {
        question: { es: "¿Se incluyen seguro todo riesgo y mantenimiento?", en: "Are insurance and maintenance included?" },
        answer: {
          es: "Esta herramienta calcula la financiación exacta. Añade seguro, combustible y mantenimiento en tu presupuesto mensual.",
          en: "This tool models exact loan financing; factor insurance, fuel, and maintenance separately in your budget.",
        },
      },
    ],
    relatedSlugs: ["loan", "loan-comparison", "budget-50-30-20", "ear-apr-converter"],
  },
  {
    slug: "debt-payoff",
    category: "credit",
    title: { es: "Calculadora de Deudas: Avalancha vs. Bola de Nieve", en: "Debt Payoff Calculator (Avalanche vs. Snowball)" },
    shortDescription: {
      es: "Compara matemáticamente cuánto dinero y meses ahorras pagando tus deudas con Avalancha frente a Bola de Nieve.",
      en: "Compare exact interest and months saved across multiple debts using Debt Avalanche vs. Debt Snowball.",
    },
    seoTitle: {
      es: "Calculadora Avalancha vs. Bola de Nieve | Plan para Salir de Deudas",
      en: "Debt Avalanche vs. Snowball Calculator | Multi-Debt Payoff Planner",
    },
    seoDescription: {
      es: "Introduce tus tarjetas y préstamos junto a un abono extra mensual y compara los métodos Avalancha y Bola de Nieve con cifras exactas.",
      en: "Enter all your debts plus an extra monthly budget and compare exact payoff time and interest between Avalanche and Snowball.",
    },
    answerSummary: {
      es: "El método Avalancha prioriza la deuda con mayor tasa de interés (ahorra más dinero), mientras Bola de Nieve prioriza el saldo menor para lograr victorias rápidas.",
      en: "Debt Avalanche targets the highest interest rate first (lowest total cost), while Debt Snowball targets the smallest balance for quick wins.",
    },
    formula: "Avalancha: ordenar por tasa ↓  |  Bola de Nieve: ordenar por saldo ↑  (reinvirtiendo cuotas liberadas)",
    formulaNote: {
      es: "Cuando se liquida una deuda, su cuota mínima se suma automáticamente al presupuesto extra para acelerar la siguiente.",
      en: "Once a debt is paid off, its minimum payment automatically rolls into the next target debt.",
    },
    exampleText: {
      es: "Ejemplo: una deuda de $2.000 al 10% y otra de $5.000 al 28% con $200 extra/mes ahorran cientos en intereses usando Avalancha.",
      en: "Example: a $2,000 debt at 10% and $5,000 debt at 28% with $200 extra/month saves hundreds in interest under Avalanche.",
    },
    keywords: "salir de deudas avalancha bola de nieve debt payoff avalanche snowball tarjetas",
    fields: [
      { name: "extra_monthly_payment", label: { es: "Presupuesto extra mensual para deudas", en: "Extra monthly debt budget" }, type: "decimal", defaultValue: "200" },
      {
        name: "debts",
        label: { es: "Lista de deudas actuales", en: "Current debts list" },
        type: "list_objects",
        defaultValue: [
          { name: "Tarjeta A", balance: "2000", annual_rate_percent: "12", min_payment: "65" },
          { name: "Tarjeta B", balance: "5000", annual_rate_percent: "28", min_payment: "160" },
          { name: "Préstamo", balance: "3500", annual_rate_percent: "16", min_payment: "120" },
        ],
        listFields: [
          { name: "name", label: { es: "Deuda", en: "Debt" }, type: "text", defaultValue: "Deuda" },
          { name: "balance", label: { es: "Saldo", en: "Balance" }, type: "decimal", defaultValue: "1000" },
          { name: "annual_rate_percent", label: { es: "Tasa %", en: "APR %" }, type: "decimal", defaultValue: "20" },
          { name: "min_payment", label: { es: "Pago mín.", en: "Min pay" }, type: "decimal", defaultValue: "50" },
        ],
      },
    ],
    kpis: [
      { key: "interest_saved_with_avalanche", label: { es: "Interés ahorrado (Avalancha)", en: "Interest saved (Avalanche)" }, format: "currency", highlight: true },
      { key: "avalanche_months", label: { es: "Meses (Avalancha)", en: "Months (Avalanche)" }, format: "months", highlight: true },
      { key: "avalanche_total_interest", label: { es: "Interés total Avalancha", en: "Avalanche interest" }, format: "currency" },
      { key: "snowball_months", label: { es: "Meses (Bola de Nieve)", en: "Months (Snowball)" }, format: "months" },
      { key: "snowball_total_interest", label: { es: "Interés total Bola de Nieve", en: "Snowball interest" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Cuál método es matemáticamente mejor?", en: "Which method is mathematically superior?" },
        answer: {
          es: "Avalancha siempre paga menos o igual interés total que Bola de Nieve porque elimina primero el dinero más caro.",
          en: "Avalanche always pays less or equal total interest because it eliminates the highest borrowing cost first.",
        },
      },
      {
        question: { es: "¿Cuándo tiene sentido usar Bola de Nieve?", en: "When does Debt Snowball make sense?" },
        answer: {
          es: "Cuando la diferencia en intereses es pequeña y cerrar una deuda pequeña rápido te ayuda a mantener disciplina emocional.",
          en: "When the interest gap is small and eliminating a small account quickly helps you stay committed.",
        },
      },
      {
        question: { es: "¿Qué es el efecto cascada de cuotas?", en: "How does payment rollover work?" },
        answer: {
          es: "Cada vez que liquidas una obligación, no gastas esa cuota: la sumas al pago de la siguiente deuda hasta quedar libre de deudas.",
          en: "Each time a debt hits zero, its minimum payment rolls onto the next debt, accelerating payoff speed.",
        },
      },
    ],
    relatedSlugs: ["credit-card-payoff", "loan", "budget-50-30-20", "emergency-fund"],
  },
  {
    slug: "ear-apr-converter",
    category: "credit",
    title: { es: "Conversor de Tasas: Efectivo Anual (EA) ↔ Nominal / Mensual", en: "Effective Annual Rate (EAR / APR) Converter" },
    shortDescription: {
      es: "Convierte tasas Efectivo Anual (EA), Nominal Anual (APR), Mes Vencido (MV) y Diaria con precisión exacta.",
      en: "Convert between Effective Annual Rate (EAR), Nominal APR, Monthly Effective, and Daily rates accurately.",
    },
    seoTitle: {
      es: "Conversor de Tasa Efectivo Anual (EA) a Mes Vencido y Nominal",
      en: "EAR to APR & Monthly Rate Converter Calculator Online",
    },
    seoDescription: {
      es: "Convierte cualquier tasa de interés entre Efectivo Anual (EA), Nominal Anual (APR), Mes Vencido (MV) y diaria para comparar bancos, CDTs y créditos.",
      en: "Convert interest rates between Effective Annual Rate (EAR), Nominal APR, periodic monthly, and daily rates to compare loans and CDs.",
    },
    answerSummary: {
      es: "Permite comparar créditos, tarjetas y CDTs expresados en distintas bases convirtiendo entre Efectivo Anual (EA), Nominal (APR) y Mes Vencido.",
      en: "Standardizes loans, cards, and CDs quoted on different bases by converting seamlessly between EAR, APR, and monthly effective rates.",
    },
    formula: "EA = (1 + APR / n)^n − 1   |   Tasa_Mensual = (1 + EA)^(1/12) − 1",
    formulaNote: {
      es: "n es la frecuencia de capitalización por año (12 para mes vencido, 4 trimestral, 365 diario).",
      en: "n is compounding periods per year (12 for monthly, 4 for quarterly, 365 for daily).",
    },
    exampleText: {
      es: "Ejemplo: 12% Nominal Anual Mes Vencido (1% mensual) equivale exactamente a 12,6825% Efectivo Anual (EA).",
      en: "Example: 12% Nominal APR compounded monthly (1% per month) equals exactly 12.6825% Effective Annual Rate (EAR).",
    },
    keywords: "conversor tasas efectivo anual ea mes vencido nominal apr mv tasa interes colombia",
    fields: [
      { name: "input_rate_percent", label: { es: "Tasa de entrada (%)", en: "Input rate (%)" }, type: "decimal", defaultValue: "12" },
      {
        name: "rate_type",
        label: { es: "Tipo de tasa ingresada", en: "Input rate type" },
        type: "select",
        defaultValue: "nominal_annual",
        options: [
          { value: "nominal_annual", label: { es: "Nominal Anual (APR)", en: "Nominal Annual (APR)" } },
          { value: "effective_annual", label: { es: "Efectivo Anual (EA)", en: "Effective Annual (EAR)" } },
          { value: "periodic", label: { es: "Periódica (ej. Mes Vencido)", en: "Periodic (e.g. Monthly)" } },
        ],
      },
      {
        name: "compounding_per_year",
        label: { es: "Capitalización por año", en: "Compounding periods/year" },
        type: "select",
        defaultValue: "12",
        options: [
          { value: "1", label: { es: "Anual (1)", en: "Annual (1)" } },
          { value: "2", label: { es: "Semestral (2)", en: "Semi-annual (2)" } },
          { value: "4", label: { es: "Trimestral (4)", en: "Quarterly (4)" } },
          { value: "12", label: { es: "Mensual (12)", en: "Monthly (12)" } },
          { value: "365", label: { es: "Diaria (365)", en: "Daily (365)" } },
        ],
      },
    ],
    kpis: [
      { key: "effective_annual_rate_percent", label: { es: "Efectivo Anual (EA)", en: "Effective Annual (EAR)" }, format: "percent", highlight: true },
      { key: "nominal_annual_rate_percent", label: { es: "Nominal Anual (APR)", en: "Nominal Annual (APR)" }, format: "percent", highlight: true },
      { key: "monthly_effective_rate_percent", label: { es: "Mes Vencido (EM)", en: "Monthly Effective" }, format: "percent" },
      { key: "periodic_rate_percent", label: { es: "Tasa periódica", en: "Periodic rate" }, format: "percent" },
      { key: "daily_effective_rate_percent", label: { es: "Tasa diaria efectiva", en: "Daily effective rate" }, format: "percent" },
    ],
    faqs: [
      {
        question: { es: "¿Por qué 1% mensual NO es 12% Efectivo Anual?", en: "Why is 1% per month NOT 12% EAR?" },
        answer: {
          es: "Porque al capitalizarse cada mes los intereses generan intereses: (1.01)^12 − 1 = 12,6825% EA, no 12%.",
          en: "Because monthly compounding earns interest on interest: (1.01)^12 − 1 = 12.6825% EAR, not 12%.",
        },
      },
      {
        question: { es: "¿Qué tasa debo usar para comparar dos bancos?", en: "Which rate should I use to compare banks?" },
        answer: {
          es: "Compara siempre en Efectivo Anual (EA / APY), ya que unifica las distintas frecuencias de capitalización en una sola métrica real.",
          en: "Always compare using Effective Annual Rate (EAR / APY), which normalizes different compounding schedules.",
        },
      },
      {
        question: { es: "¿Cómo paso una tasa EA a Mes Vencido (MV)?", en: "How do I convert EAR to a monthly rate?" },
        answer: {
          es: "Selecciona 'Efectivo Anual (EA)', deja capitalización en 12 y lee el valor exacto en 'Mes Vencido (EM)'.",
          en: "Select 'Effective Annual (EAR)', keep compounding at 12, and read the exact Monthly Effective output.",
        },
      },
    ],
    relatedSlugs: ["cd-fixed-deposit", "loan", "credit-card-payoff", "compound-interest"],
  },
  {
    slug: "loan-comparison",
    category: "credit",
    title: { es: "Comparador de Préstamos (Oferta A vs. Oferta B)", en: "Loan Comparison Calculator (Offer A vs. B)" },
    shortDescription: {
      es: "Compara dos ofertas de crédito con distintas tasas, plazos y comisiones para elegir la más barata.",
      en: "Compare two competing loan offers with different APRs, terms, and origination fees side by side.",
    },
    seoTitle: {
      es: "Comparador de Préstamos Bancarios Online | Cuál Crédito Conviene Más",
      en: "Loan Comparison Calculator Online | Compare Two Loan Offers",
    },
    seoDescription: {
      es: "Compara cuota mensual, intereses totales y comisiones de dos préstamos bancarios para saber exactamente cuál te ahorra más dinero.",
      en: "Compare monthly payment, total interest, and upfront fees across two loan offers to identify the lowest total cost.",
    },
    answerSummary: {
      es: "Compara el costo total real (cuotas + comisiones de apertura) de dos créditos con diferentes plazos y tasas para identificar el ganador matemático.",
      en: "Compares total lifetime cost (all payments plus origination fees) of two loans across different terms and APRs.",
    },
    formula: "Costo_Total = (Cuota_Mensual × Plazo_Meses) + Comisión_Apertura",
    formulaNote: {
      es: "Un préstamo con cuota mensual más baja puede terminar costando mucho más en intereses si el plazo es más largo.",
      en: "A lower monthly payment can still cost far more overall if stretched across a longer repayment term.",
    },
    exampleText: {
      es: "Ejemplo: $20.000 al 8,5% en 48 meses vs. 7,5% en 60 meses — el plazo más corto suele ahorrar intereses totales pese a tener cuota mayor.",
      en: "Example: $20,000 at 8.5% for 48 months vs. 7.5% for 60 months highlights the trade-off between monthly cash flow and total interest.",
    },
    keywords: "comparar prestamos creditos bancos cual conviene mas oferta a vs b",
    fields: [
      { name: "principal", label: { es: "Monto a financiar", en: "Loan amount" }, type: "decimal", defaultValue: "20000" },
      { name: "rate_a_percent", label: { es: "Tasa anual Oferta A (%)", en: "Offer A APR (%)" }, type: "decimal", defaultValue: "8.5" },
      { name: "term_months_a", label: { es: "Plazo Oferta A (meses)", en: "Offer A term (months)" }, type: "integer", defaultValue: "48" },
      { name: "fee_a", label: { es: "Comisión apertura A", en: "Offer A origination fee" }, type: "decimal", defaultValue: "200" },
      { name: "rate_b_percent", label: { es: "Tasa anual Oferta B (%)", en: "Offer B APR (%)" }, type: "decimal", defaultValue: "7.5" },
      { name: "term_months_b", label: { es: "Plazo Oferta B (meses)", en: "Offer B term (months)" }, type: "integer", defaultValue: "60" },
      { name: "fee_b", label: { es: "Comisión apertura B", en: "Offer B origination fee" }, type: "decimal", defaultValue: "500" },
    ],
    kpis: [
      { key: "recommended_option", label: { es: "Opción más económica", en: "Lowest-cost option" }, format: "text", highlight: true },
      { key: "total_savings", label: { es: "Ahorro total", en: "Total savings" }, format: "currency", highlight: true },
      { key: "monthly_payment_a", label: { es: "Cuota mensual A", en: "Monthly payment A" }, format: "currency" },
      { key: "total_cost_a", label: { es: "Costo total A", en: "Total cost A" }, format: "currency" },
      { key: "monthly_payment_b", label: { es: "Cuota mensual B", en: "Monthly payment B" }, format: "currency" },
      { key: "total_cost_b", label: { es: "Costo total B", en: "Total cost B" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Es mejor una tasa más baja con comisión de apertura alta?", en: "Is a lower APR with higher upfront fees always better?" },
        answer: {
          es: "Depende del monto y el plazo. Esta herramienta suma la comisión inicial al total pagado para revelar cuál opción cuesta menos en total.",
          en: "It depends on loan size and term. Adding upfront fees to total payments reveals which offer actually costs less.",
        },
      },
      {
        question: { es: "¿Qué significa si la diferencia mensual es grande?", en: "What if the monthly payment gap is large?" },
        answer: {
          es: "Verifica que la cuota más económica en costo total quepa cómodamente en tu flujo de caja mensual sin comprometer tu fondo de emergencia.",
          en: "Make sure the lowest-total-cost option still fits safely within your monthly cash-flow budget.",
        },
      },
      {
        question: { es: "¿Sirve para comparar hipotecas o créditos de auto?", en: "Can I use it for mortgages or auto loans?" },
        answer: {
          es: "Sí, admite cualquier plazo hasta 600 meses (50 años) con amortización estándar de cuota fija.",
          en: "Yes, it supports terms up to 600 months (50 years) using standard fixed-payment amortization.",
        },
      },
    ],
    relatedSlugs: ["loan", "mortgage-refinance", "auto-loan", "ear-apr-converter"],
  },
];
