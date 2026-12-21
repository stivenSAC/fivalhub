import type { CalculatorDefinition } from "./types";

export const REAL_ESTATE_AND_PERSONAL_CALCULATORS: CalculatorDefinition[] = [
  // ==================== 3. REAL ESTATE & MORTGAGES (4) ====================
  {
    slug: "mortgage",
    category: "real-estate",
    title: { es: "Simulador de Hipoteca (PITI + HOA)", en: "Mortgage Payment Calculator (PITI + HOA)" },
    shortDescription: {
      es: "Calcula cuota mensual real incluyendo capital, intereses, impuesto predial, seguro y administración.",
      en: "Compute true monthly housing payment including principal, interest, property tax, insurance, and HOA.",
    },
    seoTitle: {
      es: "Simulador de Hipoteca Online | Cuota Mensual, Seguros y Amortización",
      en: "Mortgage Calculator Online | Monthly PITI Payment & Amortization",
    },
    seoDescription: {
      es: "Calcula tu hipoteca con precisión Decimal: cuota de capital e intereses, predial, seguros, administración y tabla anual de amortización.",
      en: "Calculate your exact monthly mortgage payment including taxes, insurance, HOA, total interest, and annual amortization table.",
    },
    answerSummary: {
      es: "Muestra el desembolso mensual completo de tu vivienda (PITI + HOA) y cuánto pagarás en intereses a lo largo de toda la vida del crédito.",
      en: "Shows your complete monthly housing payment (PITI + HOA) alongside total lifetime interest and annual equity build-up.",
    },
    formula: "Cuota_Total = P×[i(1+i)^n / ((1+i)^n − 1)] + (Predial/12) + (Seguro/12) + HOA",
    formulaNote: {
      es: "P es el precio de la vivienda menos la cuota inicial; incluir impuestos y seguros evita subestimar el gasto mensual real.",
      en: "P is home price minus down payment; adding property tax, insurance, and HOA shows your real monthly obligation.",
    },
    exampleText: {
      es: "Ejemplo: casa de $350.000 con 20% inicial ($70.000) al 6,5% a 30 años → $1.769,79 de capital+interés más impuestos/seguro.",
      en: "Example: $350,000 home with 20% down ($70,000) at 6.5% over 30 years → $1,769.79 P&I plus taxes/insurance.",
    },
    keywords: "hipoteca vivienda casa mortgage cuota mensual piti credito hipotecario",
    fields: [
      { name: "home_price", label: { es: "Precio de la vivienda", en: "Home price" }, type: "decimal", defaultValue: "350000" },
      { name: "down_payment", label: { es: "Cuota inicial", en: "Down payment" }, type: "decimal", defaultValue: "70000" },
      { name: "annual_rate_percent", label: { es: "Tasa anual (%)", en: "Annual rate (%)" }, type: "decimal", defaultValue: "6.5" },
      { name: "term_years", label: { es: "Plazo (años)", en: "Term (years)" }, type: "integer", defaultValue: "30" },
      { name: "annual_property_tax", label: { es: "Impuesto predial anual", en: "Annual property tax" }, type: "decimal", defaultValue: "3600" },
      { name: "annual_insurance", label: { es: "Seguro anual de vivienda", en: "Annual home insurance" }, type: "decimal", defaultValue: "1200" },
      { name: "monthly_hoa", label: { es: "Administración / HOA mensual", en: "Monthly HOA fee" }, type: "decimal", defaultValue: "150" },
    ],
    kpis: [
      { key: "total_monthly_payment", label: { es: "Pago mensual total", en: "Total monthly payment" }, format: "currency", highlight: true },
      { key: "monthly_principal_interest", label: { es: "Capital + interés mensual", en: "Monthly P&I" }, format: "currency" },
      { key: "loan_amount", label: { es: "Monto hipotecado", en: "Loan amount" }, format: "currency" },
      { key: "total_interest", label: { es: "Intereses totales", en: "Total interest" }, format: "currency" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "year",
      xLabelPrefix: { es: "Año ", en: "Yr " },
      series: [
        { key: "remaining_balance", label: { es: "Saldo hipoteca", en: "Remaining balance" }, color: "#0F766E", area: true },
        { key: "interest_paid", label: { es: "Interés anual", en: "Yearly interest" }, color: "#D97706" },
      ],
    },
    table: {
      arrayKey: "schedule",
      title: { es: "Amortización anual de la hipoteca", en: "Annual mortgage amortization" },
      columns: [
        { key: "year", label: { es: "Año", en: "Year" }, format: "integer" },
        { key: "principal_paid", label: { es: "Capital pagado", en: "Principal paid" }, format: "currency" },
        { key: "interest_paid", label: { es: "Interés pagado", en: "Interest paid" }, format: "currency" },
        { key: "remaining_balance", label: { es: "Saldo restante", en: "Remaining balance" }, format: "currency" },
      ],
    },
    faqs: [
      {
        question: { es: "¿Cuánto debería ser mi cuota inicial mínima?", en: "How much down payment should I save?" },
        answer: {
          es: "Un 20%–30% reduce significativamente los intereses totales y evita seguros adicionales de hipoteca (PMI).",
          en: "Putting 20%–30% down lowers lifetime interest significantly and typically avoids private mortgage insurance (PMI).",
        },
      },
      {
        question: { es: "¿Qué porcentaje de mis ingresos puede destinarse a hipoteca?", en: "What share of income should go to a mortgage?" },
        answer: {
          es: "Como estándar prudente, la cuota total de vivienda no debería exceder el 28%–30% de tus ingresos mensuales netos.",
          en: "As a prudent guideline, total monthly housing costs should stay at or below 28%–30% of household income.",
        },
      },
      {
        question: { es: "¿Conviene comparar comprar frente a alquilar?", en: "Should I compare buying vs. renting?" },
        answer: {
          es: "Sí: prueba nuestra Calculadora Comprar vs. Alquilar para incluir valorización, costo de oportunidad y gastos de mantenimiento.",
          en: "Yes—use our Rent vs. Buy Calculator to factor appreciation, maintenance, and investment opportunity cost.",
        },
      },
    ],
    relatedSlugs: ["rent-vs-buy", "mortgage-refinance", "rental-yield", "loan"],
  },
  {
    slug: "rental-yield",
    category: "real-estate",
    title: { es: "Calculadora de Rentabilidad de Alquiler (Cap Rate & Cash-on-Cash)", en: "Rental Property Yield & Cap Rate Calculator" },
    shortDescription: {
      es: "Evalúa inmuebles para inversión: Yield bruto, NOI, Cap Rate, flujo de caja mensual y Cash-on-Cash.",
      en: "Analyze investment properties: Gross Yield, NOI, Cap Rate, monthly cash flow, and Cash-on-Cash return.",
    },
    seoTitle: {
      es: "Calculadora de Rentabilidad de Alquiler, Cap Rate y Cash-on-Cash",
      en: "Rental Yield, Cap Rate & Cash-on-Cash Return Calculator",
    },
    seoDescription: {
      es: "Calcula el Cap Rate, NOI, rendimiento bruto de arriendo y retorno Cash-on-Cash de cualquier inmueble de inversión gratis.",
      en: "Calculate Cap Rate, Net Operating Income (NOI), gross rental yield, and Cash-on-Cash return for any rental property.",
    },
    answerSummary: {
      es: "Mide si una propiedad en arriendo genera flujo de caja positivo tras vacancia, gastos operativos e hipoteca, separando Cap Rate de Cash-on-Cash.",
      en: "Measures whether a rental property produces positive cash flow after vacancy, operating costs, and mortgage, separating Cap Rate from Cash-on-Cash.",
    },
    formula: "NOI = Renta_Anual × (1 − vacancia) − Gastos_Op   |   Cap Rate = NOI / Precio   |   CoC = CashFlow_Anual / Efectivo_Invertido",
    formulaNote: {
      es: "El Cap Rate ignora la financiación (compara inmuebles en igualdad); Cash-on-Cash mide el rendimiento real sobre tu dinero puesto.",
      en: "Cap Rate evaluates the property independent of debt; Cash-on-Cash measures return on the actual cash you invested.",
    },
    exampleText: {
      es: "Ejemplo: inmueble de $250.000 con $2.200/mes de renta, 5% vacancia y $4.800/año de gastos produce un Cap Rate de 8,11%.",
      en: "Example: $250,000 property renting at $2,200/mo with 5% vacancy and $4,800 annual expenses achieves an 8.11% Cap Rate.",
    },
    keywords: "rentabilidad alquiler arriendo cap rate cash on cash bienes raices inmueble noi",
    fields: [
      { name: "property_price", label: { es: "Precio del inmueble", en: "Property price" }, type: "decimal", defaultValue: "250000" },
      { name: "down_payment", label: { es: "Cuota inicial (efectivo)", en: "Down payment (cash)" }, type: "decimal", defaultValue: "50000" },
      { name: "closing_costs", label: { es: "Escrituración / remodelación inicial", en: "Closing & rehab costs" }, type: "decimal", defaultValue: "7500" },
      { name: "monthly_rent", label: { es: "Arriendo mensual bruto", en: "Gross monthly rent" }, type: "decimal", defaultValue: "2200" },
      { name: "vacancy_rate_percent", label: { es: "Vacancia esperada (%)", en: "Expected vacancy (%)" }, type: "decimal", defaultValue: "5" },
      { name: "annual_operating_expenses", label: { es: "Gastos anuales (predial, admin, mant.)", en: "Annual operating expenses" }, type: "decimal", defaultValue: "4800" },
      { name: "monthly_mortgage_payment", label: { es: "Cuota hipoteca mensual (0 si contado)", en: "Monthly mortgage (0 if cash)" }, type: "decimal", defaultValue: "1200" },
    ],
    kpis: [
      { key: "cap_rate_percent", label: { es: "Cap Rate", en: "Cap Rate" }, format: "percent", highlight: true },
      { key: "cash_on_cash_return_percent", label: { es: "Retorno Cash-on-Cash", en: "Cash-on-Cash return" }, format: "percent", highlight: true },
      { key: "monthly_cash_flow", label: { es: "Flujo de caja mensual", en: "Monthly cash flow" }, format: "currency" },
      { key: "net_operating_income", label: { es: "NOI anual", en: "Annual NOI" }, format: "currency" },
      { key: "gross_rental_yield_percent", label: { es: "Yield bruto anual", en: "Gross rental yield" }, format: "percent" },
    ],
    faqs: [
      {
        question: { es: "¿Cuál es un buen Cap Rate en bienes raíces?", en: "What is considered a good Cap Rate?" },
        answer: {
          es: "En vivienda residencial tradicional suele oscilar entre 4% y 8% según la ciudad y el riesgo. Compáralo siempre con bonos libres de riesgo y CDTs.",
          en: "Residential rentals often range from 4% to 8% depending on location and risk. Always compare it against sovereign yields and REITs.",
        },
      },
      {
        question: { es: "¿Qué gastos debo incluir en gastos operativos anuales?", en: "Which costs belong in operating expenses?" },
        answer: {
          es: "Impuesto predial, administración/HOA no asumida por el inquilino, seguro, mantenimiento preventivo (1% anual del valor) y comisión de inmobiliaria.",
          en: "Property taxes, landlord HOA fees, insurance, maintenance reserves (~1% of property value/year), and property management fees.",
        },
      },
      {
        question: { es: "¿Por qué Cash-on-Cash puede ser menor o mayor que el Cap Rate?", en: "Why can Cash-on-Cash differ from Cap Rate?" },
        answer: {
          es: "Si la tasa de la hipoteca es menor al Cap Rate, el apalancamiento amplifica el Cash-on-Cash; si la deuda es más cara que el Cap Rate, lo reduce.",
          en: "When mortgage interest is below the Cap Rate, leverage boosts Cash-on-Cash; when borrowing costs exceed the Cap Rate, leverage drags it down.",
        },
      },
    ],
    relatedSlugs: ["mortgage", "rent-vs-buy", "dividend", "real-return"],
  },
  {
    slug: "rent-vs-buy",
    category: "real-estate",
    title: { es: "Calculadora Comprar vs. Alquilar Vivienda", en: "Rent vs. Buy Home Calculator" },
    shortDescription: {
      es: "Compara tu patrimonio neto comprando vivienda frente a alquilar e invertir la cuota inicial en bolsa.",
      en: "Compare long-term net worth of buying a home versus renting and investing the down payment.",
    },
    seoTitle: {
      es: "Calculadora Comprar vs. Alquilar Casa Online | Análisis de Patrimonio",
      en: "Rent vs. Buy Home Calculator Online | Net Worth Comparison",
    },
    seoDescription: {
      es: "Simula año a año si financieramente conviene comprar o arrendar vivienda considerando hipoteca, valorización, mantenimiento y retorno alternativo.",
      en: "Simulate year-by-year net worth of buying versus renting including mortgage, appreciation, upkeep, and investment opportunity cost.",
    },
    answerSummary: {
      es: "Compara el patrimonio neto final de comprar (vivienda valorizada menos saldo hipoteca y venta) frente a alquilar e invertir la diferencia en mercados.",
      en: "Compares ending net worth of owning (appreciated home minus remaining loan and selling costs) against renting and investing the cash difference.",
    },
    formula: "Patrimonio_Compra = Valor_Casa×0.94 − Saldo_Hipoteca  vs.  Patrimonio_Alquiler = Portafolio_Invertido",
    formulaNote: {
      es: "Incluye costos típicos de cierre de compra (3%) y venta (6%) para reflejar el costo real de cambiar de vivienda.",
      en: "Includes standard 3% buying closing costs and 6% selling costs to reflect real transaction friction.",
    },
    exampleText: {
      es: "Ejemplo: en horizontes cortos (<5 años) alquilar suele ganar por los costos de cierre; en plazos largos (10+ años) comprar suele alcanzar el punto de equilibrio.",
      en: "Example: over short horizons (<5 years) renting often wins due to transaction costs; over 10+ years owning frequently breaks even.",
    },
    keywords: "comprar vs alquilar arrendar casa vivienda hipoteca rent vs buy",
    fields: [
      { name: "home_price", label: { es: "Precio de la vivienda", en: "Home price" }, type: "decimal", defaultValue: "350000" },
      { name: "down_payment_percent", label: { es: "Cuota inicial (%)", en: "Down payment (%)" }, type: "decimal", defaultValue: "20" },
      { name: "mortgage_rate_percent", label: { es: "Tasa hipotecaria anual (%)", en: "Mortgage rate (%)" }, type: "decimal", defaultValue: "6.5" },
      { name: "mortgage_term_years", label: { es: "Plazo hipoteca (años)", en: "Mortgage term (years)" }, type: "integer", defaultValue: "30" },
      { name: "annual_home_appreciation_percent", label: { es: "Valorización anual vivienda (%)", en: "Annual home appreciation (%)" }, type: "decimal", defaultValue: "3.5" },
      { name: "annual_ownership_cost_percent", label: { es: "Mantenimiento + predial anual (%)", en: "Annual upkeep & tax (%)" }, type: "decimal", defaultValue: "1.5" },
      { name: "monthly_rent", label: { es: "Alquiler mensual equivalente", en: "Equivalent monthly rent" }, type: "decimal", defaultValue: "1900" },
      { name: "annual_rent_increase_percent", label: { es: "Aumento anual del alquiler (%)", en: "Annual rent growth (%)" }, type: "decimal", defaultValue: "3.0" },
      { name: "investment_return_percent", label: { es: "Retorno si inviertes el dinero (%)", en: "Alternative investment return (%)" }, type: "decimal", defaultValue: "7.0" },
      { name: "horizon_years", label: { es: "Horizonte de análisis (años)", en: "Horizon (years)" }, type: "integer", defaultValue: "10" },
    ],
    kpis: [
      { key: "recommended_choice", label: { es: "Opción ganadora", en: "Recommended choice" }, format: "text", highlight: true },
      { key: "net_advantage", label: { es: "Ventaja patrimonial", en: "Net worth advantage" }, format: "currency", highlight: true },
      { key: "buyer_net_worth", label: { es: "Patrimonio comprando", en: "Buyer net worth" }, format: "currency" },
      { key: "renter_net_worth", label: { es: "Patrimonio alquilando", en: "Renter net worth" }, format: "currency" },
      { key: "break_even_year", label: { es: "Año punto de equilibrio", en: "Break-even year" }, format: "integer" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "year",
      xLabelPrefix: { es: "Año ", en: "Yr " },
      series: [
        { key: "buyer_net_worth", label: { es: "Comprando", en: "Buying" }, color: "#0F766E", area: true },
        { key: "renter_net_worth", label: { es: "Alquilando + Invirtiendo", en: "Renting + Investing" }, color: "#0284C7" },
      ],
    },
    faqs: [
      {
        question: { es: "¿Por qué influye tanto el horizonte de años?", en: "Why does time horizon matter so much?" },
        answer: {
          es: "Los gastos de escrituración, impuestos y comisiones de compra/venta se amortizan solo si permaneces suficientes años en el inmueble.",
          en: "Upfront closing and selling transaction costs take several years of appreciation and principal paydown to recover.",
        },
      },
      {
        question: { es: "¿Qué asume sobre el dinero del inquilino?", en: "What does it assume about the renter's savings?" },
        answer: {
          es: "Asume disciplina financiera: el inquilino invierte la cuota inicial ahorrada y cualquier diferencia mensual a la tasa de retorno que indiques.",
          en: "It assumes disciplined investing: the renter invests the saved down payment and monthly cash-flow difference at your chosen return rate.",
        },
      },
      {
        question: { es: "¿Qué significa un punto de equilibrio N/D?", en: "What if break-even year shows N/A?" },
        answer: {
          es: "Indica que dentro del horizonte simulado, alquilar e invertir supera al patrimonio de comprar durante todos los años.",
          en: "It means renting and investing maintained a higher net worth throughout every year of the simulated horizon.",
        },
      },
    ],
    relatedSlugs: ["mortgage", "rental-yield", "compound-interest", "net-worth"],
  },
  {
    slug: "mortgage-refinance",
    category: "real-estate",
    title: { es: "Calculadora de Refinanciación de Hipoteca", en: "Mortgage Refinance Break-Even Calculator" },
    shortDescription: {
      es: "Calcula cuántos meses tardas en recuperar los gastos de cierre y cuánto ahorras al bajar tu tasa hipotecaria.",
      en: "Determine exact break-even months on closing costs and lifetime savings from refinancing your mortgage.",
    },
    seoTitle: {
      es: "Calculadora de Refinanciación o Compra de Cartera Hipotecaria",
      en: "Mortgage Refinance Break-Even & Savings Calculator",
    },
    seoDescription: {
      es: "Evalúa si te conviene refinanciar o hacer compra de cartera de tu hipoteca: ahorro mensual, meses de punto de equilibrio y ahorro neto total.",
      en: "Evaluate whether refinancing your mortgage pays off: monthly savings, closing-cost break-even months, and net lifetime savings.",
    },
    answerSummary: {
      es: "Compara tu hipoteca actual frente a una nueva tasa y plazo, calculando el punto exacto en meses en que recuperas los gastos de cierre.",
      en: "Compares your existing mortgage against a new rate and term to reveal exact closing-cost break-even months and lifetime net savings.",
    },
    formula: "Meses_Equilibrio = Costos_Cierre / (Cuota_Actual − Cuota_Nueva)",
    formulaNote: {
      es: "Refinanciar suele ser rentable si planeas conservar la propiedad más tiempo que los meses de equilibrio y el ahorro neto total es positivo.",
      en: "Refinancing makes financial sense when you plan to keep the home longer than the break-even period and lifetime net savings are positive.",
    },
    exampleText: {
      es: "Ejemplo: bajar $240.000 del 7,2% al 5,8% con $4.500 de cierre ahorra $209/mes y se paga solo en ~21,5 meses.",
      en: "Example: dropping $240,000 from 7.2% to 5.8% with $4,500 closing costs saves ~$209/month and breaks even in ~21.5 months.",
    },
    keywords: "refinanciar hipoteca compra cartera bajar tasa mortgage refinance break even",
    fields: [
      { name: "remaining_balance", label: { es: "Saldo actual de hipoteca", en: "Remaining mortgage balance" }, type: "decimal", defaultValue: "240000" },
      { name: "current_rate_percent", label: { es: "Tasa actual anual (%)", en: "Current APR (%)" }, type: "decimal", defaultValue: "7.2" },
      { name: "remaining_months", label: { es: "Meses restantes actuales", en: "Current remaining months" }, type: "integer", defaultValue: "300" },
      { name: "new_rate_percent", label: { es: "Nueva tasa anual (%)", en: "New APR (%)" }, type: "decimal", defaultValue: "5.8" },
      { name: "new_term_months", label: { es: "Nuevo plazo (meses)", en: "New term (months)" }, type: "integer", defaultValue: "300" },
      { name: "closing_costs", label: { es: "Gastos de cierre / estudio", en: "Closing / refinance costs" }, type: "decimal", defaultValue: "4500" },
    ],
    kpis: [
      { key: "is_worth_refinancing", label: { es: "¿Conviene refinanciar?", en: "Worth refinancing?" }, format: "boolean", highlight: true },
      { key: "monthly_savings", label: { es: "Ahorro mensual", en: "Monthly savings" }, format: "currency", highlight: true },
      { key: "break_even_months", label: { es: "Equilibrio (meses)", en: "Break-even (months)" }, format: "months" },
      { key: "lifetime_net_savings", label: { es: "Ahorro neto total", en: "Lifetime net savings" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Reiniciar el plazo a 30 años puede hacerme pagar más intereses?", en: "Can resetting the term to 30 years increase total interest?" },
        answer: {
          es: "Sí. Por eso nuestra calculadora muestra tanto el ahorro mensual como el 'Ahorro neto total' durante toda la vida del crédito.",
          en: "Yes. That is why we display both monthly payment relief and total lifetime net savings after closing costs.",
        },
      },
      {
        question: { es: "¿Cuántos puntos debe bajar la tasa para que valga la pena?", en: "How much lower should the rate be?" },
        answer: {
          es: "Tradicionalmente 0,75%–1,00% o más, aunque en saldos altos incluso 0,50% puede generar un punto de equilibrio menor a 24 meses.",
          en: "Usually 0.75%–1.00%+, though on larger balances even a 0.50% drop can break even within 24 months.",
        },
      },
      {
        question: { es: "¿Aplica para compra de cartera hipotecaria en LATAM?", en: "Does this work for mortgage transfers?" },
        answer: {
          es: "Sí, coloca en gastos de cierre cualquier avalúo, estudio de títulos o registro para medir el beneficio real neto.",
          en: "Yes, enter appraisal, title, or registration charges under closing costs for exact net savings.",
        },
      },
    ],
    relatedSlugs: ["mortgage", "loan-comparison", "loan", "ear-apr-converter"],
  },

  // ==================== 4. PERSONAL FINANCE & FIRE (7) ====================
  {
    slug: "retirement",
    category: "personal-finance",
    title: { es: "Calculadora de Retiro y Jubilación", en: "Retirement & Pension Projection Calculator" },
    shortDescription: {
      es: "Proyecta tu capital nominal y real al retirarte, ingreso mensual sostenible y brecha frente a tu meta.",
      en: "Project nominal and inflation-adjusted retirement savings, sustainable monthly withdrawal, and funding gap.",
    },
    seoTitle: {
      es: "Calculadora de Retiro y Jubilación Online (Ajustada por Inflación)",
      en: "Retirement Savings & Income Calculator (Inflation-Adjusted)",
    },
    seoDescription: {
      es: "Simula tu fondo de retiro en dinero nominal y real, calcula tu pensión mensual sostenible con la regla del 4% y verifica si vas en camino.",
      en: "Simulate retirement wealth in nominal and real dollars, sustainable monthly income via the 4% rule, and whether you are on track.",
    },
    answerSummary: {
      es: "Modela la acumulación hasta tu edad de retiro ajustada por inflación y verifica si tu capital cubrirá el ingreso anual deseado mediante retiros seguros.",
      en: "Models accumulation until retirement age adjusted for inflation and checks whether your nest egg sustains your desired annual income.",
    },
    formula: "Meta_Retiro = Ingreso_Anual_Deseado / SWR   |   Retiro_Mensual = (Capital_Real × SWR) / 12",
    formulaNote: {
      es: "SWR (Safe Withdrawal Rate) suele tomarse en 4% anual (regla del 4%, equivalente a 25× gastos anuales).",
      en: "SWR (Safe Withdrawal Rate) defaults to 4% annually (equivalent to 25× annual spending).",
    },
    exampleText: {
      es: "Ejemplo: empezar a los 30 años con $25.000 y aportar $800/mes al 7,5% hasta los 60 genera un capital real sólido para retiro.",
      en: "Example: starting at age 30 with $25,000 and investing $800/month at 7.5% until 60 builds substantial inflation-adjusted retirement income.",
    },
    keywords: "jubilacion retiro pension fire ahorros vejez retirement calculator",
    fields: [
      { name: "current_age", label: { es: "Edad actual", en: "Current age" }, type: "integer", defaultValue: "30" },
      { name: "retirement_age", label: { es: "Edad objetivo de retiro", en: "Target retirement age" }, type: "integer", defaultValue: "60" },
      { name: "current_savings", label: { es: "Ahorro invertido actual", en: "Current invested savings" }, type: "decimal", defaultValue: "25000" },
      { name: "monthly_contribution", label: { es: "Aporte mensual", en: "Monthly contribution" }, type: "decimal", defaultValue: "800" },
      { name: "annual_return_percent", label: { es: "Retorno anual esperado (%)", en: "Expected annual return (%)" }, type: "decimal", defaultValue: "7.5" },
      { name: "annual_inflation_percent", label: { es: "Inflación anual (%)", en: "Annual inflation (%)" }, type: "decimal", defaultValue: "2.5" },
      { name: "desired_annual_income", label: { es: "Ingreso anual deseado (en dinero de hoy)", en: "Desired annual income (today's money)" }, type: "decimal", defaultValue: "48000" },
      { name: "safe_withdrawal_rate_percent", label: { es: "Tasa segura de retiro — SWR (%)", en: "Safe withdrawal rate — SWR (%)" }, type: "decimal", defaultValue: "4" },
    ],
    kpis: [
      { key: "projected_real_balance", label: { es: "Capital real proyectado", en: "Projected real balance" }, format: "currency", highlight: true },
      { key: "sustainable_monthly_withdrawal", label: { es: "Retiro mensual sostenible", en: "Sustainable monthly income" }, format: "currency", highlight: true },
      { key: "fire_target_number", label: { es: "Capital objetivo", en: "Target nest egg" }, format: "currency" },
      { key: "is_on_track", label: { es: "¿En camino a la meta?", en: "On track?" }, format: "boolean" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "age",
      xLabelPrefix: { es: "Edad ", en: "Age " },
      series: [
        { key: "nominal_balance", label: { es: "Balance nominal", en: "Nominal balance" }, color: "#64748B" },
        { key: "real_balance", label: { es: "Balance real (hoy)", en: "Real balance (today $)" }, color: "#0F766E", area: true },
      ],
    },
    faqs: [
      {
        question: { es: "¿Por qué diferenciamos entre capital nominal y capital real?", en: "Why distinguish between nominal and real retirement balance?" },
        answer: {
          es: "En 30 años la inflación reduce el poder adquisitivo del dinero. El capital real te muestra exactamente cuánto equivale en poder de compra de hoy.",
          en: "Over 30 years inflation erodes purchasing power. Real balance expresses your future portfolio in today's dollars.",
        },
      },
      {
        question: { es: "¿Qué es la regla del 4%?", en: "What is the 4% rule?" },
        answer: {
          es: "Basada en el Trinity Study, sugiere que retirar un 4% anual ajustado por inflación de una cartera diversificada suele sostener un retiro de 30 años.",
          en: "Originating from the Trinity Study, it suggests withdrawing 4% annually (inflation-adjusted) from a diversified portfolio over a 30-year retirement.",
        },
      },
      {
        question: { es: "¿Cómo cierro la brecha si no estoy en camino?", en: "How can I close a retirement funding gap?" },
        answer: {
          es: "Las tres palancas más efectivas son aumentar el aporte mensual, extender 2–5 años la edad de retiro o reducir comisiones de inversión.",
          en: "The three biggest levers are raising monthly contributions, extending retirement age by 2–5 years, or lowering investment fees.",
        },
      },
    ],
    relatedSlugs: ["fire-number", "compound-interest", "inflation", "savings-goal"],
  },
  {
    slug: "fire-number",
    category: "personal-finance",
    title: { es: "Calculadora de Número FIRE y Libertad Financiera", en: "FIRE Number & Years to Freedom Calculator" },
    shortDescription: {
      es: "Calcula tu Número FIRE (Lean, Estándar y Fat FIRE), tu progreso actual y años exactos hasta la independencia financiera.",
      en: "Compute your Lean, Standard, and Fat FIRE targets, current progress, and exact years to financial independence.",
    },
    seoTitle: {
      es: "Calculadora Número FIRE (Lean, Standard, Fat FIRE) | Libertad Financiera",
      en: "FIRE Number Calculator (Lean, Standard & Fat FIRE) | Years to Freedom",
    },
    seoDescription: {
      es: "Descubre cuánto dinero necesitas para lograr independencia financiera (FIRE), tu porcentaje de avance y en cuántos años lo alcanzas.",
      en: "Calculate your exact Financial Independence Retire Early (FIRE) target number, progress percentage, and years to freedom.",
    },
    answerSummary: {
      es: "Tu Número FIRE es el capital invertido necesario para cubrir el 100% de tus gastos anuales sin depender de un salario activo.",
      en: "Your FIRE Number is the invested portfolio required to cover 100% of annual living expenses without needing earned income.",
    },
    formula: "FIRE = Gastos_Anuales / SWR   |   Lean = 0.75×FIRE   |   Fat = 1.50×FIRE",
    formulaNote: {
      es: "Proyectado con retorno real (ya descontando inflación) para que las metas se mantengan en dinero de hoy.",
      en: "Projected using expected real return (net of inflation) so targets stay directly comparable in today's purchasing power.",
    },
    exampleText: {
      es: "Ejemplo: gastos de $36.000/año con SWR 4% → Número FIRE = $900.000 (Lean FIRE $675.000, Fat FIRE $1.350.000).",
      en: "Example: $36,000/yr spending at 4% SWR → Standard FIRE = $900,000 (Lean $675,000, Fat $1,350,000).",
    },
    keywords: "fire libertad financiera independencia financiera lean fire fat fire regla 4 por ciento",
    fields: [
      { name: "annual_expenses", label: { es: "Gastos anuales de vida", en: "Annual living expenses" }, type: "decimal", defaultValue: "36000" },
      { name: "current_portfolio", label: { es: "Portafolio invertido actual", en: "Current invested portfolio" }, type: "decimal", defaultValue: "100000" },
      { name: "annual_savings", label: { es: "Ahorro / inversión anual", en: "Annual savings invested" }, type: "decimal", defaultValue: "24000" },
      { name: "expected_real_return_percent", label: { es: "Retorno real esperado (%)", en: "Expected real return (%)" }, type: "decimal", defaultValue: "5" },
      { name: "safe_withdrawal_rate_percent", label: { es: "Tasa segura de retiro — SWR (%)", en: "Safe withdrawal rate (%)" }, type: "decimal", defaultValue: "4" },
    ],
    kpis: [
      { key: "fire_number", label: { es: "Número FIRE (Estándar)", en: "Standard FIRE number" }, format: "currency", highlight: true },
      { key: "years_to_fire", label: { es: "Años hasta FIRE", en: "Years to FIRE" }, format: "years", highlight: true },
      { key: "current_progress_percent", label: { es: "Progreso actual", en: "Current progress" }, format: "percent" },
      { key: "lean_fire_number", label: { es: "Lean FIRE (75%)", en: "Lean FIRE (75%)" }, format: "currency" },
      { key: "fat_fire_number", label: { es: "Fat FIRE (150%)", en: "Fat FIRE (150%)" }, format: "currency" },
    ],
    chart: {
      arrayKey: "schedule",
      xKey: "year",
      xLabelPrefix: { es: "Año ", en: "Yr " },
      series: [
        { key: "portfolio_value", label: { es: "Portafolio", en: "Portfolio" }, color: "#0F766E", area: true },
        { key: "fire_target", label: { es: "Meta FIRE", en: "FIRE target" }, color: "#D97706" },
      ],
    },
    faqs: [
      {
        question: { es: "¿Cuál es la diferencia entre Lean FIRE, FIRE y Fat FIRE?", en: "What is Lean FIRE vs. Standard FIRE vs. Fat FIRE?" },
        answer: {
          es: "Lean FIRE cubre un presupuesto austero (75% del gasto estándar), Standard FIRE cubre tu estilo de vida actual (100%) y Fat FIRE añade un margen amplio de confort (150%).",
          en: "Lean FIRE covers minimalist expenses (75%), Standard FIRE covers current lifestyle (100%), and Fat FIRE funds an expanded lifestyle (150%).",
        },
      },
      {
        question: { es: "¿Para retiros muy largos (40+ años) sigue aplicando el 4%?", en: "Does 4% still work for 40+ year early retirements?" },
        answer: {
          es: "Muchos planificadores FIRE usan una tasa más conservadora del 3,25%–3,5% (≈29×–31× gastos) cuando planean retirarse antes de los 45 años.",
          en: "Many early retirees prefer a conservative 3.25%–3.5% SWR (~29×–31× expenses) for 40–50 year horizons.",
        },
      },
      {
        question: { es: "¿Qué impacta más los años hasta FIRE: tus gastos o tu retorno?", en: "What moves years-to-FIRE faster: expenses or returns?" },
        answer: {
          es: "Reducir gastos tiene doble impacto: baja tu Número FIRE objetivo y aumenta simultáneamente tu ahorro anual.",
          en: "Lowering spending delivers a double boost: it shrinks your FIRE target while simultaneously increasing your annual savings.",
        },
      },
    ],
    relatedSlugs: ["retirement", "compound-interest", "budget-50-30-20", "net-worth"],
  },
  {
    slug: "savings-goal",
    category: "personal-finance",
    title: { es: "Calculadora de Meta de Ahorro", en: "Savings Goal Calculator" },
    shortDescription: {
      es: "Calcula exactamente cuánto debes ahorrar cada mes para alcanzar cualquier objetivo financiero en tu plazo.",
      en: "Find the exact monthly deposit required to reach any financial target within your desired timeline.",
    },
    seoTitle: {
      es: "Calculadora de Meta de Ahorro Mensual Online",
      en: "Savings Goal Monthly Contribution Calculator Online",
    },
    seoDescription: {
      es: "Descubre cuánto ahorrar al mes para comprar vivienda, viajar o reunir un capital, teniendo en cuenta ahorros actuales y tasa de rendimiento.",
      en: "Find out how much to save each month for a home down payment, tuition, or financial milestone considering current savings and yield.",
    },
    answerSummary: {
      es: "Resuelve la cuota mensual exacta de ahorro necesaria para llegar a tu meta aprovechando el interés compuesto sobre tus ahorros actuales y nuevos aportes.",
      en: "Solves for the exact monthly contribution needed to hit your target amount leveraging compound interest on existing and new savings.",
    },
    formula: "Aporte_Mensual = [Meta − Ahorro_Actual×(1+i)^n] / [((1+i)^n − 1) / i]",
    formulaNote: {
      es: "Si tus ahorros actuales ya alcanzarán la meta solo con intereses, la calculadora indica cuota mensual $0.",
      en: "If existing savings will already compound to your target, required monthly contribution is $0.",
    },
    exampleText: {
      es: "Ejemplo: llegar a $50.000 en 5 años partiendo de $5.000 al 6% anual requiere $620,62/mes.",
      en: "Example: reaching $50,000 in 5 years starting from $5,000 at 6% annual return requires $620.62/month.",
    },
    keywords: "meta ahorro cuanto ahorrar al mes objetivo financiero savings goal",
    fields: [
      { name: "target_amount", label: { es: "Meta financiera objetivo", en: "Target goal amount" }, type: "decimal", defaultValue: "50000" },
      { name: "current_savings", label: { es: "Ahorro actual", en: "Current savings" }, type: "decimal", defaultValue: "5000" },
      { name: "annual_rate_percent", label: { es: "Rendimiento anual esperado (%)", en: "Expected annual yield (%)" }, type: "decimal", defaultValue: "6" },
      { name: "years", label: { es: "Plazo (años)", en: "Timeframe (years)" }, type: "integer", defaultValue: "5" },
    ],
    kpis: [
      { key: "required_monthly_contribution", label: { es: "Ahorro mensual necesario", en: "Required monthly savings" }, format: "currency", highlight: true },
      { key: "total_contributions", label: { es: "Total aportado", en: "Total contributions" }, format: "currency" },
      { key: "total_interest_earned", label: { es: "Intereses a favor", en: "Interest earned" }, format: "currency" },
      { key: "is_already_funded", label: { es: "¿Meta cubierta?", en: "Already funded?" }, format: "boolean" },
    ],
    faqs: [
      {
        question: { es: "¿Qué tasa debo usar para metas de corto plazo (<3 años)?", en: "What rate should I use for short-term goals (<3 years)?" },
        answer: {
          es: "Para plazos cortos prioriza liquidez y bajo riesgo (cuentas de alto rendimiento, CDTs o bonos del Tesoro cortos), evitando volatilidad bursátil.",
          en: "For short horizons prioritize principal safety (high-yield savings, CDs, or short-term T-Bills) over volatile equities.",
        },
      },
      {
        question: { es: "¿Qué ocurre si ingreso 0% de rendimiento?", en: "What if I enter 0% return?" },
        answer: {
          es: "Divide la diferencia entre tu meta y tu ahorro actual exactamente entre el total de meses.",
          en: "It divides the remaining shortfall evenly across the total number of months.",
        },
      },
      {
        question: { es: "¿Puedo guardar varias metas en FivalHub?", en: "Can I track multiple savings goals in FivalHub?" },
        answer: {
          es: "Sí, puedes guardar esta simulación o crear metas persistentes en el módulo de Finanzas Personales.",
          en: "Yes, save this calculation or create tracked goals inside FivalHub's Personal Finance workspace.",
        },
      },
    ],
    relatedSlugs: ["emergency-fund", "compound-interest", "budget-50-30-20", "cd-fixed-deposit"],
  },
  {
    slug: "emergency-fund",
    category: "personal-finance",
    title: { es: "Calculadora de Fondo de Emergencia", en: "Emergency Fund Calculator" },
    shortDescription: {
      es: "Determina tu colchón ideal de 3 a 12 meses de gastos esenciales, cobertura actual y meses para completarlo.",
      en: "Size your 3–12 month safety cushion, check current coverage months, and calculate time to reach your goal.",
    },
    seoTitle: {
      es: "Calculadora de Fondo de Emergencia Online | Cuánto Necesitas Ahorrar",
      en: "Emergency Fund Calculator | How Many Months of Expenses to Save",
    },
    seoDescription: {
      es: "Calcula el monto exacto de tu fondo de emergencia según tus gastos esenciales mensuales y descubre en cuántos meses lo completas.",
      en: "Calculate your exact emergency fund target based on essential monthly living costs and see how many months it takes to build.",
    },
    answerSummary: {
      es: "Calcula tu fondo de emergencia multiplicando tus gastos esenciales mensuales por los meses de cobertura objetivo (normalmente 3 a 6 meses).",
      en: "Computes your emergency cushion as essential monthly expenses multiplied by your target coverage months (typically 3 to 6 months).",
    },
    formula: "Fondo_Objetivo = Gastos_Esenciales_Mensuales × Meses_Objetivo",
    formulaNote: {
      es: "Incluye solo gastos esenciales: vivienda, alimentación, servicios, salud, transporte y cuotas mínimas obligatorias.",
      en: "Include essential expenses only: housing, groceries, utilities, healthcare, transportation, and minimum debt obligations.",
    },
    exampleText: {
      es: "Ejemplo: $2.000/mes de gastos esenciales × 6 meses = $12.000 objetivo; con $4.000 actuales y $500/mes de ahorro lo completas en 16 meses.",
      en: "Example: $2,000/mo essential costs × 6 months = $12,000 target; with $4,000 saved and $500/mo deposits, you finish in 16 months.",
    },
    keywords: "fondo emergencia colchon financiero gastos esenciales ahorro seguridad emergency fund",
    fields: [
      { name: "monthly_essential_expenses", label: { es: "Gastos esenciales mensuales", en: "Monthly essential expenses" }, type: "decimal", defaultValue: "2000" },
      { name: "target_months", label: { es: "Meses de cobertura objetivo", en: "Target coverage (months)" }, type: "integer", defaultValue: "6" },
      { name: "current_emergency_savings", label: { es: "Ahorro actual en el fondo", en: "Current emergency savings" }, type: "decimal", defaultValue: "4000" },
      { name: "monthly_savings_capacity", label: { es: "Aporte mensual posible", en: "Monthly savings capacity" }, type: "decimal", defaultValue: "500" },
    ],
    kpis: [
      { key: "target_fund", label: { es: "Fondo objetivo", en: "Target emergency fund" }, format: "currency", highlight: true },
      { key: "amount_remaining", label: { es: "Monto faltante", en: "Amount remaining" }, format: "currency" },
      { key: "coverage_months_current", label: { es: "Meses cubiertos hoy", en: "Current coverage" }, format: "months" },
      { key: "funding_progress_percent", label: { es: "Avance", en: "Progress" }, format: "percent", highlight: true },
      { key: "months_to_goal", label: { es: "Meses para completar", en: "Months to goal" }, format: "months" },
    ],
    faqs: [
      {
        question: { es: "¿Cuántos meses debo cubrir: 3, 6 o 12?", en: "Should I save 3, 6, or 12 months?" },
        answer: {
          es: "3–6 meses suelen bastar con empleo estable y doble ingreso familiar; 6–12 meses son recomendables para independientes, freelancers o con dependientes.",
          en: "3–6 months fits stable dual-income households; 6–12 months is safer for freelancers, variable income, or sole earners.",
        },
      },
      {
        question: { es: "¿Dónde conviene guardar el fondo de emergencia?", en: "Where should I keep my emergency fund?" },
        answer: {
          es: "En instrumentos líquidos y de muy bajo riesgo (cuenta remunerada a la vista o ETFs de letras del Tesoro como SGOV/BIL), nunca en activos volátiles.",
          en: "In highly liquid, low-risk accounts (high-yield savings or ultra-short Treasury bills), never in volatile stocks or crypto.",
        },
      },
      {
        question: { es: "¿Debo completar el fondo antes de invertir en bolsa?", en: "Should I finish my emergency fund before investing?" },
        answer: {
          es: "Tener al menos 3 meses cubiertos evita vender tus inversiones en pérdidas ante cualquier imprevisto laboral o médico.",
          en: "Having at least 3 months covered prevents forced selling of long-term investments during a market downturn.",
        },
      },
    ],
    relatedSlugs: ["budget-50-30-20", "savings-goal", "cd-fixed-deposit", "net-worth"],
  },
  {
    slug: "inflation",
    category: "personal-finance",
    title: { es: "Calculadora de Inflación y Poder Adquisitivo", en: "Inflation & Purchasing Power Calculator" },
    shortDescription: {
      es: "Calcula cuánto perderá tu dinero por inflación y cuánto necesitarás en el futuro para comprar lo mismo.",
      en: "See how inflation erodes purchasing power and how much money you will need in the future to buy the same basket.",
    },
    seoTitle: {
      es: "Calculadora de Inflación y Pérdida de Poder Adquisitivo Online",
      en: "Inflation & Purchasing Power Loss Calculator Online",
    },
    seoDescription: {
      es: "Mide el impacto compuesto de la inflación sobre tus ahorros y descubre qué suma futura equivale al valor de tu dinero hoy.",
      en: "Measure compounding inflation erosion on your savings and find the future equivalent amount of today's money.",
    },
    answerSummary: {
      es: "La inflación actúa como interés compuesto en contra del efectivo quieto, reduciendo el poder adquisitivo real año tras año.",
      en: "Inflation compounds against idle cash, steadily reducing what a fixed sum of money can buy year after year.",
    },
    formula: "Equivalente_Futuro = Monto × (1 + π)^t   |   Poder_Real = Monto / (1 + π)^t",
    formulaNote: {
      es: "Donde π es la tasa de inflación anual promedio y t el número de años.",
      en: "Where π is average annual inflation rate and t is number of years.",
    },
    exampleText: {
      es: "Ejemplo: con 3,5% de inflación anual durante 10 años, $10.000 equivalen a solo $7.089,19 de poder de compra real (-29,11%).",
      en: "Example: at 3.5% annual inflation over 10 years, $10,000 drops to $7,089.19 in real purchasing power (-29.11%).",
    },
    keywords: "inflacion ipc poder adquisitivo dinero futuro depreciacion inflation calculator",
    fields: [
      { name: "amount", label: { es: "Monto actual", en: "Current amount" }, type: "decimal", defaultValue: "10000" },
      { name: "annual_inflation_percent", label: { es: "Inflación anual promedio (%)", en: "Average annual inflation (%)" }, type: "decimal", defaultValue: "3.5" },
      { name: "years", label: { es: "Años", en: "Years" }, type: "integer", defaultValue: "10" },
    ],
    kpis: [
      { key: "real_purchasing_power", label: { es: "Poder adquisitivo real", en: "Real purchasing power" }, format: "currency", highlight: true },
      { key: "future_equivalent_amount", label: { es: "Monto futuro equivalente", en: "Future equivalent needed" }, format: "currency" },
      { key: "purchasing_power_loss_percent", label: { es: "Pérdida de poder adquisitivo", en: "Purchasing power loss" }, format: "percent", highlight: true },
    ],
    faqs: [
      {
        question: { es: "¿Dónde puedo consultar la inflación real de mi país?", en: "Where can I check my country's official inflation?" },
        answer: {
          es: "En el módulo de Economía Macro de FivalHub tienes series oficiales históricas del IPC del Banco Mundial para 12 economías, incluyendo Colombia, EE. UU., México y España.",
          en: "Visit FivalHub's Macro Economy section for official World Bank CPI inflation series across 12 major economies.",
        },
      },
      {
        question: { es: "¿Cómo proteger ahorros frente a la inflación?", en: "How can I protect savings against inflation?" },
        answer: {
          es: "Invirtiendo a largo plazo en activos productivos (ETFs globales, acciones, bonos indexados a inflación TIPS/UVR o bienes raíces) con retorno real positivo.",
          en: "By allocating long-term capital into productive assets (global equities, TIPS inflation-protected bonds, or real estate) with positive real yield.",
        },
      },
      {
        question: { es: "¿Por qué el efectivo en cuenta corriente pierde valor?", en: "Why does idle cash lose value?" },
        answer: {
          es: "Si el saldo nominal no cambia mientras los precios suben cada año, el número de bienes que puedes adquirir disminuye exponencialmente.",
          en: "When prices rise annually while a checking balance earns near 0%, the real goods that balance can purchase shrink exponentially.",
        },
      },
    ],
    relatedSlugs: ["real-return", "retirement", "rule-of-72", "cd-fixed-deposit"],
  },
  {
    slug: "budget-50-30-20",
    category: "personal-finance",
    title: { es: "Calculadora de Presupuesto 50/30/20", en: "50/30/20 Budget Calculator" },
    shortDescription: {
      es: "Divide tu ingreso mensual neto en Necesidades (50%), Deseos (30%) y Ahorro/Inversión (20%) con porcentajes ajustables.",
      en: "Split monthly after-tax income into Needs (50%), Wants (30%), and Savings/Investing (20%) with customizable ratios.",
    },
    seoTitle: {
      es: "Calculadora de Presupuesto 50/30/20 Online | Organiza tu Salario",
      en: "50/30/20 Budget Rule Calculator Online | Monthly & Annual Split",
    },
    seoDescription: {
      es: "Aplica la regla 50/30/20 (o tus propios porcentajes) sobre tu ingreso mensual neto y descubre cuánto ahorrar e invertir cada mes y al año.",
      en: "Apply the 50/30/20 budget rule (or custom ratios) to your monthly net income and see exact monthly and annual allocations.",
    },
    answerSummary: {
      es: "La regla 50/30/20 asigna el 50% de tu ingreso neto a necesidades, 30% a estilo de vida y 20% a ahorro, inversión y pago acelerado de deudas.",
      en: "The 50/30/20 rule directs 50% of after-tax income to essentials, 30% to discretionary wants, and 20% to savings, investing, or extra debt payoff.",
    },
    formula: "Necesidades = Ingreso × 50%  |  Deseos = Ingreso × 30%  |  Ahorro = Ingreso × 20%",
    formulaNote: {
      es: "Puedes personalizar los porcentajes (ej. 50/20/30 para acelerar FIRE) siempre que sumen 100%.",
      en: "Customize the percentages (e.g., 50/20/30 to accelerate FIRE) as long as all three sum to 100%.",
    },
    exampleText: {
      es: "Ejemplo: con $4.000 netos mensuales → $2.000 necesidades, $1.200 deseos y $800/mes ($9.600/año) para ahorro e inversión.",
      en: "Example: on $4,000 monthly net income → $2,000 needs, $1,200 wants, and $800/mo ($9,600/yr) for savings & investing.",
    },
    keywords: "presupuesto 50 30 20 regla ahorro salario sueldo gastos personales budget",
    fields: [
      { name: "monthly_net_income", label: { es: "Ingreso mensual neto", en: "Monthly net income" }, type: "decimal", defaultValue: "4000" },
      { name: "needs_percent", label: { es: "Necesidades (%)", en: "Needs (%)" }, type: "decimal", defaultValue: "50" },
      { name: "wants_percent", label: { es: "Deseos / estilo de vida (%)", en: "Wants / lifestyle (%)" }, type: "decimal", defaultValue: "30" },
      { name: "savings_percent", label: { es: "Ahorro e inversión (%)", en: "Savings & investing (%)" }, type: "decimal", defaultValue: "20" },
    ],
    kpis: [
      { key: "monthly_needs", label: { es: "Necesidades / mes", en: "Monthly needs" }, format: "currency" },
      { key: "monthly_wants", label: { es: "Deseos / mes", en: "Monthly wants" }, format: "currency" },
      { key: "monthly_savings", label: { es: "Ahorro e inversión / mes", en: "Monthly savings" }, format: "currency", highlight: true },
      { key: "annual_savings", label: { es: "Ahorro anual proyectado", en: "Annual savings" }, format: "currency", highlight: true },
    ],
    faqs: [
      {
        question: { es: "¿Se calcula sobre salario bruto o neto?", en: "Should I use gross or net income?" },
        answer: {
          es: "Siempre sobre ingreso neto (lo que realmente llega a tu cuenta bancaria después de impuestos y aportes obligatorios de nómina).",
          en: "Always use after-tax net take-home pay so your budget matches actual available cash.",
        },
      },
      {
        question: { es: "¿En qué categoría van los pagos mínimos de deudas?", en: "Where do minimum debt payments belong?" },
        answer: {
          es: "Las cuotas mínimas obligatorias van en Necesidades (50%); cualquier abono extra para salir más rápido de deudas va en el bloque del 20%.",
          en: "Required minimum payments belong in Needs (50%); extra principal payments count toward the 20% Savings/Debt bucket.",
        },
      },
      {
        question: { es: "¿Qué hago si mis necesidades superan el 50%?", en: "What if my essential costs exceed 50%?" },
        answer: {
          es: "Ajusta temporalmente a 60/20/20 o 65/20/15 mientras reduces costos fijos o incrementas ingresos, manteniendo siempre un porcentaje de ahorro automático.",
          en: "Temporarily adjust to 60/20/20 or 65/20/15 while optimizing fixed costs, keeping automated savings intact.",
        },
      },
    ],
    relatedSlugs: ["emergency-fund", "hourly-salary", "savings-goal", "fire-number"],
  },
  {
    slug: "net-worth",
    category: "personal-finance",
    title: { es: "Calculadora de Patrimonio Neto", en: "Net Worth Calculator" },
    shortDescription: {
      es: "Suma tus activos (efectivo, inversiones, cripto, propiedades) menos pasivos para medir tu salud patrimonial.",
      en: "Total your assets (cash, investments, crypto, real estate) minus liabilities to measure true net worth.",
    },
    seoTitle: {
      es: "Calculadora de Patrimonio Neto Online | Activos, Pasivos y Ratio de Deuda",
      en: "Net Worth Calculator Online | Assets, Liabilities & Debt Ratio",
    },
    seoDescription: {
      es: "Calcula tu patrimonio neto total, patrimonio líquido y ratio de endeudamiento sobre activos de forma instantánea y privada.",
      en: "Calculate total net worth, liquid net worth, and debt-to-asset ratio instantly with exact Decimal accuracy.",
    },
    answerSummary: {
      es: "El patrimonio neto (Activos − Pasivos) es el indicador definitivo de progreso financiero personal, más allá del nivel de ingresos.",
      en: "Net worth (Total Assets − Total Liabilities) is the single clearest scorecard of overall financial health.",
    },
    formula: "Patrimonio_Neto = Σ Activos − Σ Pasivos   |   Ratio_Deuda = (Pasivos / Activos) × 100",
    formulaNote: {
      es: "El patrimonio neto líquido excluye bienes raíces e hipoteca para reflejar tu liquidez real disponible.",
      en: "Liquid net worth excludes illiquid real estate and mortgage debt to highlight accessible financial reserves.",
    },
    exampleText: {
      es: "Ejemplo: $210.000 en activos y $90.000 en pasivos arrojan un patrimonio neto de $120.000 y ratio de deuda de 42,86%.",
      en: "Example: $210,000 in assets minus $90,000 in liabilities yields $120,000 net worth and a 42.86% debt-to-asset ratio.",
    },
    keywords: "patrimonio neto activos pasivos riqueza finanzas personales net worth calculator",
    fields: [
      { name: "cash_and_savings", label: { es: "Efectivo y cuentas de ahorro", en: "Cash & savings" }, type: "decimal", defaultValue: "15000" },
      { name: "investments", label: { es: "Acciones, ETFs y fondos", en: "Stocks, ETFs & funds" }, type: "decimal", defaultValue: "45000" },
      { name: "crypto", label: { es: "Criptomonedas", en: "Cryptocurrencies" }, type: "decimal", defaultValue: "10000" },
      { name: "real_estate", label: { es: "Valor de bienes raíces", en: "Real estate market value" }, type: "decimal", defaultValue: "180000" },
      { name: "other_assets", label: { es: "Otros activos (vehículos, negocios)", en: "Other assets" }, type: "decimal", defaultValue: "15000" },
      { name: "mortgage_debt", label: { es: "Saldo de hipoteca", en: "Mortgage balance" }, type: "decimal", defaultValue: "110000" },
      { name: "credit_card_debt", label: { es: "Deuda tarjetas de crédito", en: "Credit card debt" }, type: "decimal", defaultValue: "3000" },
      { name: "other_loans", label: { es: "Otros préstamos (auto, libre inv.)", en: "Other loans" }, type: "decimal", defaultValue: "12000" },
    ],
    kpis: [
      { key: "net_worth", label: { es: "Patrimonio neto", en: "Net worth" }, format: "currency", highlight: true },
      { key: "liquid_net_worth", label: { es: "Patrimonio neto líquido", en: "Liquid net worth" }, format: "currency", highlight: true },
      { key: "total_assets", label: { es: "Total activos", en: "Total assets" }, format: "currency" },
      { key: "total_liabilities", label: { es: "Total pasivos", en: "Total liabilities" }, format: "currency" },
      { key: "debt_to_asset_ratio_percent", label: { es: "Ratio Deuda / Activos", en: "Debt-to-Asset ratio" }, format: "percent" },
    ],
    faqs: [
      {
        question: { es: "¿Con qué frecuencia debo medir mi patrimonio neto?", en: "How often should I track net worth?" },
        answer: {
          es: "Actualizarlo cada mes o trimestre te permite ver la tendencia real sin distraerte con el ruido diario del mercado.",
          en: "Reviewing monthly or quarterly reveals long-term trajectory without obsessing over daily market swings.",
        },
      },
      {
        question: { es: "¿Qué es un ratio Deuda/Activos saludable?", en: "What is a healthy Debt-to-Asset ratio?" },
        answer: {
          es: "Por debajo del 30%–40% suele considerarse sólido; al acercarse a la jubilación lo ideal es tender hacia 0%.",
          en: "Below 30%–40% is generally solid, trending down toward 0% as you approach financial independence.",
        },
      },
      {
        question: { es: "¿Por qué importa el patrimonio neto líquido?", en: "Why does liquid net worth matter?" },
        answer: {
          es: "Una persona puede tener un inmueble valioso pero poca liquidez; conocer tu patrimonio líquido te dice cuánto puedes movilizar sin vender tu casa.",
          en: "Someone can be 'house rich, cash poor'; liquid net worth shows accessible capital without selling property.",
        },
      },
    ],
    relatedSlugs: ["fire-number", "debt-payoff", "portfolio-rebalance", "emergency-fund"],
  },
];
