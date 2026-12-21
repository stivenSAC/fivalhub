import type { CalculatorDefinition } from "./types";

export const TRADING_AND_BUSINESS_CALCULATORS: CalculatorDefinition[] = [
  // ==================== 5. TRADING, CRYPTO & FX (5) ====================
  {
    slug: "position-size",
    category: "trading",
    title: { es: "Calculadora de Tamaño de Posición y Riesgo/Beneficio", en: "Position Size & Risk/Reward Calculator" },
    shortDescription: {
      es: "Calcula unidades exactas a comprar según tu balance, riesgo máximo %, entrada, stop-loss y take-profit.",
      en: "Calculate exact share or coin size from account balance, risk %, entry, stop-loss, and target price.",
    },
    seoTitle: {
      es: "Calculadora de Tamaño de Posición (Position Size) y Ratio R/B",
      en: "Position Size & Risk/Reward Ratio Calculator for Traders",
    },
    seoDescription: {
      es: "Controla el riesgo por operación en acciones, cripto y forex calculando tamaño exacto de posición, riesgo monetario y ratio riesgo/beneficio.",
      en: "Manage per-trade risk in stocks, crypto, and forex by computing exact position units, dollar risk, and risk/reward ratio.",
    },
    answerSummary: {
      es: "Define cuántas unidades comprar para que, si se ejecuta tu stop-loss, pierdas exactamente el porcentaje de cuenta definido (ej. 1%–2%).",
      en: "Determines exact position size so hitting your stop-loss caps your loss at your predefined account risk percentage (e.g., 1%–2%).",
    },
    formula: "Unidades = (Balance × Riesgo%) / |Entrada − StopLoss|   |   R:B = |Objetivo − Entrada| / |Entrada − StopLoss|",
    formulaNote: {
      es: "Funciona tanto para operaciones en largo (Long) como en corto (Short) con hasta 8 decimales.",
      en: "Works identically for both Long and Short setups with 8-decimal precision for crypto or fractional shares.",
    },
    exampleText: {
      es: "Ejemplo: cuenta de $20.000 arriesgando 1% ($200) con entrada en $100 y stop en $95 → comprar 40 unidades ($4.000 de posición).",
      en: "Example: $20,000 account risking 1% ($200) with $100 entry and $95 stop → buy 40 units ($4,000 position value).",
    },
    keywords: "position size tamano posicion stop loss trading gestion riesgo ratio riesgo beneficio",
    fields: [
      { name: "account_balance", label: { es: "Balance de la cuenta", en: "Account balance" }, type: "decimal", defaultValue: "20000" },
      { name: "risk_percent", label: { es: "Riesgo por operación (%)", en: "Risk per trade (%)" }, type: "decimal", defaultValue: "1" },
      { name: "entry_price", label: { es: "Precio de entrada", en: "Entry price" }, type: "decimal", defaultValue: "100" },
      { name: "stop_loss_price", label: { es: "Precio de Stop-Loss", en: "Stop-loss price" }, type: "decimal", defaultValue: "95" },
      { name: "target_price", label: { es: "Precio objetivo (opcional)", en: "Target price (optional)" }, type: "decimal", defaultValue: "115", optional: true },
    ],
    kpis: [
      { key: "position_units", label: { es: "Unidades a operar", en: "Position size (units)" }, format: "decimal", highlight: true },
      { key: "position_value", label: { es: "Valor de la posición", en: "Position value" }, format: "currency", highlight: true },
      { key: "risk_amount", label: { es: "Riesgo máximo ($)", en: "Max risk amount" }, format: "currency" },
      { key: "risk_reward_ratio", label: { es: "Ratio Beneficio/Riesgo", en: "Reward/Risk ratio" }, format: "decimal" },
      { key: "potential_profit", label: { es: "Beneficio potencial", en: "Potential profit" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Qué porcentaje de cuenta recomiendan arriesgar los profesionales?", en: "What risk percentage do disciplined traders use?" },
        answer: {
          es: "Entre 0,5% y 2% por operación. Arriesgar 1% permite soportar 10 pérdidas seguidas conservando más del 90% del capital.",
          en: "Typically 0.5% to 2% per trade. Risking 1% lets you survive a 10-trade drawdown with over 90% of capital intact.",
        },
      },
      {
        question: { es: "¿Por qué la posición puede superar el 100% de mi cuenta?", en: "Why can position value exceed 100% of my account?" },
        answer: {
          es: "Cuando el stop-loss está muy pegado al precio de entrada, el cálculo requiere apalancamiento. En cuentas al contado (spot) limita la posición al 100% disponible.",
          en: "A very tight stop-loss mathematically implies leverage. For cash/spot accounts, cap position value at 100% of available capital.",
        },
      },
      {
        question: { es: "¿Cuál es un ratio Beneficio/Riesgo atractivo?", en: "What is a solid Reward-to-Risk ratio?" },
        answer: {
          es: "Un ratio de 2:1 o superior permite ser rentable incluso acertando menos del 40% de las operaciones (verifica tu ventaja en Esperanza Matemática).",
          en: "A 2:1 or better ratio can be profitable even below a 40% win rate—verify your edge with our Expectancy & Kelly calculator.",
        },
      },
    ],
    relatedSlugs: ["risk-of-ruin", "crypto-profit", "stock-average-price", "capital-gains-tax"],
  },
  {
    slug: "currency-conversion",
    category: "trading",
    title: { es: "Calculadora de Conversión de Divisas y Spread FX", en: "Currency Conversion & FX Spread Calculator" },
    shortDescription: {
      es: "Calcula el monto neto recibido y la tasa efectiva real al cambiar divisas con comisiones y spread bancario.",
      en: "Compute net converted amount and true effective exchange rate after FX percentage spread and fixed transfer fees.",
    },
    seoTitle: {
      es: "Calculadora de Conversión de Divisas con Comisión y Spread Real",
      en: "Currency Conversion & FX Fee / Spread Calculator Online",
    },
    seoDescription: {
      es: "Calcula exactamente cuánto recibes al convertir dólares, euros o pesos descontando comisiones porcentuales, tarifas fijas y tasa efectiva.",
      en: "Calculate exact net proceeds when converting currencies after percentage spreads, fixed wire fees, and effective FX rate.",
    },
    answerSummary: {
      es: "Revela el costo oculto del cambio de divisas comparando la conversión bruta frente al monto neto y la tasa de cambio efectiva real.",
      en: "Exposes hidden FX transfer costs by comparing gross mid-market conversion against net received amount and effective rate.",
    },
    formula: "Neto = (Monto − Monto×Comisión% − Tarifa_Fija) × Tasa   |   Tasa_Efectiva = Neto / Monto",
    formulaNote: {
      es: "Útil para comparar bancos tradicionales, remesas (Wise, Remitly) y fondeo de brókeres en USD/EUR/COP/MXN.",
      en: "Ideal for comparing traditional bank wires, Wise, and international brokerage funding spreads.",
    },
    exampleText: {
      es: "Ejemplo: cambiar $1.000 USD a COP a 4.380 con 1,5% de spread y $5 fijos entrega $4.292.400 COP (tasa efectiva 4.292,40).",
      en: "Example: converting $1,000 USD to COP at 4,380 with 1.5% fee and $5 wire fee nets 4,292,400 COP (effective rate 4,292.40).",
    },
    keywords: "conversor divisas dolar peso euro cambio spread fx remesas trm currency conversion",
    fields: [
      { name: "amount", label: { es: "Monto origen", en: "Source amount" }, type: "decimal", defaultValue: "1000" },
      { name: "exchange_rate", label: { es: "Tipo de cambio (ej. USD/COP o EUR/USD)", en: "Exchange rate" }, type: "decimal", defaultValue: "4380" },
      { name: "fee_percent", label: { es: "Comisión / spread (%)", en: "FX fee / spread (%)" }, type: "decimal", defaultValue: "1.5" },
      { name: "fixed_fee", label: { es: "Tarifa fija en moneda origen", en: "Fixed fee (source currency)" }, type: "decimal", defaultValue: "5" },
    ],
    kpis: [
      { key: "net_converted_amount", label: { es: "Monto neto recibido", en: "Net converted amount" }, format: "decimal", highlight: true },
      { key: "effective_exchange_rate", label: { es: "Tasa efectiva real", en: "Effective FX rate" }, format: "decimal", highlight: true },
      { key: "gross_converted_amount", label: { es: "Conversión bruta sin costos", en: "Gross mid-market amount" }, format: "decimal" },
      { key: "total_fee_in_source", label: { es: "Costo total en origen", en: "Total fee (source)" }, format: "decimal" },
    ],
    faqs: [
      {
        question: { es: "¿Qué es el spread cambiario?", en: "What is an FX spread?" },
        answer: {
          es: "Es la diferencia entre la tasa oficial interbancaria (TRM/mid-market) y la tasa menos favorable que aplica un banco o casa de cambio.",
          en: "It is the markup between the interbank mid-market exchange rate and the rate quoted by a bank or money transfer service.",
        },
      },
      {
        question: { es: "¿Dónde veo las tasas de cambio actuales en FivalHub?", en: "Where can I check current FX rates in FivalHub?" },
        answer: {
          es: "En el módulo de Mercados (filtro FOREX) tienes más de 20 pares globales y latinoamericanos actualizados cada hora.",
          en: "Open the Markets hub (FOREX filter) for 20+ global and LATAM currency pairs updated hourly.",
        },
      },
      {
        question: { es: "¿Por qué la tarifa fija pesa tanto en montos pequeños?", en: "Why do fixed wire fees hurt small transfers?" },
        answer: {
          es: "Una comisión fija de $25 en una transferencia de $250 equivale al 10% del capital, por eso para montos pequeños conviene plataformas con baja tarifa fija.",
          en: "A $25 flat wire fee on a $250 transfer costs 10% immediately; low-fixed-fee rails are far cheaper for smaller amounts.",
        },
      },
    ],
    relatedSlugs: ["crypto-profit", "capital-gains-tax", "investment-return", "vat-tax"],
  },
  {
    slug: "crypto-profit",
    category: "trading",
    title: { es: "Calculadora de Ganancias y Comisiones Cripto", en: "Crypto Profit, Fees & Break-Even Calculator" },
    shortDescription: {
      es: "Calcula monedas adquiridas (8 decimales), comisiones de compra/venta, impuesto, ganancia neta y precio break-even.",
      en: "Compute exact coins bought (8 decimals), maker/taker fees, tax, net profit, ROI, and break-even exit price.",
    },
    seoTitle: {
      es: "Calculadora de Ganancias Cripto (Bitcoin, ETH, SOL) | Comisiones y Break-Even",
      en: "Crypto Profit & Fee Calculator (BTC, ETH, SOL) | Exact Break-Even",
    },
    seoDescription: {
      es: "Simula tu operación en criptomonedas descontando comisiones de exchange en entrada y salida más impuestos con precisión de 8 decimales.",
      en: "Simulate cryptocurrency trades after exchange entry/exit fees and capital gains taxes with 8-decimal precision.",
    },
    answerSummary: {
      es: "Determina tu ganancia neta real en operaciones de Bitcoin o altcoins considerando comisiones de entrada, salida e impuestos, junto al precio mínimo de salida sin pérdida.",
      en: "Calculates true net profit on Bitcoin or altcoin trades factoring in entry/exit exchange fees, taxes, and exact break-even sell price.",
    },
    formula: "BreakEven = Precio_Compra / [(1 − fee_compra) × (1 − fee_venta)]",
    formulaNote: {
      es: "Usa precisión Decimal de 8 dígitos para soportar satoshis y micro-tokens sin errores de redondeo flotante.",
      en: "Uses 8-decimal Decimal arithmetic to accurately handle satoshis and low-priced tokens without float drift.",
    },
    exampleText: {
      es: "Ejemplo: $1.000 en BTC a $50.000 vendidos a $75.000 (0,1% comisión por lado) dejan 0,01998 BTC y $497,00 antes de impuestos.",
      en: "Example: $1,000 in BTC at $50,000 sold at $75,000 (0.1% fee each side) yields 0.01998 BTC and $497.00 pre-tax profit.",
    },
    keywords: "cripto ganancias bitcoin ethereum comisiones binance kraken crypto profit calculator",
    fields: [
      { name: "investment_amount", label: { es: "Monto invertido", en: "Investment amount" }, type: "decimal", defaultValue: "2000" },
      { name: "buy_price", label: { es: "Precio de compra", en: "Buy price" }, type: "decimal", defaultValue: "60000" },
      { name: "sell_price", label: { es: "Precio de venta", en: "Sell price" }, type: "decimal", defaultValue: "90000" },
      { name: "buy_fee_percent", label: { es: "Comisión compra (%)", en: "Buy fee (%)" }, type: "decimal", defaultValue: "0.1" },
      { name: "sell_fee_percent", label: { es: "Comisión venta (%)", en: "Sell fee (%)" }, type: "decimal", defaultValue: "0.1" },
      { name: "tax_rate_percent", label: { es: "Impuesto sobre ganancia (%)", en: "Tax rate on profit (%)" }, type: "decimal", defaultValue: "15" },
    ],
    kpis: [
      { key: "net_profit", label: { es: "Ganancia neta", en: "Net profit" }, format: "currency", highlight: true },
      { key: "net_roi_percent", label: { es: "ROI neto", en: "Net ROI" }, format: "percent", highlight: true },
      { key: "coins_acquired", label: { es: "Monedas adquiridas", en: "Coins acquired" }, format: "decimal" },
      { key: "total_fees", label: { es: "Comisiones totales", en: "Total fees" }, format: "currency" },
      { key: "break_even_sell_price", label: { es: "Precio break-even", en: "Break-even price" }, format: "decimal" },
    ],
    faqs: [
      {
        question: { es: "¿Qué comisión cobran normalmente los exchanges spot?", en: "What are typical spot exchange fees?" },
        answer: {
          es: "Entre 0,10% (Binance spot) y 0,25%–0,60% (Kraken Pro / Coinbase Advanced). Compras rápidas con tarjeta suelen cobrar 1,5%–3,5%.",
          en: "Spot order-book fees typically range from 0.10% (Binance) to 0.25%–0.60% (Kraken/Coinbase Advanced), whereas instant card buys cost 1.5%–3.5%.",
        },
      },
      {
        question: { es: "¿Se cobra impuesto si la operación termina en pérdida?", en: "Is tax charged on a losing trade?" },
        answer: {
          es: "No. El motor solo aplica la tasa impositiva cuando la ganancia antes de impuestos es estrictamente positiva.",
          en: "No. Taxes are only calculated when pre-tax profit is positive.",
        },
      },
      {
        question: { es: "¿Puedo comparar exchanges de cripto en FivalHub?", en: "Can I compare crypto exchanges in FivalHub?" },
        answer: {
          es: "Sí, en nuestro Directorio de Brokers puedes comparar comisiones, regulación y monedas aceptadas entre Binance, Kraken y Coinbase.",
          en: "Yes, check our Brokers Directory to compare fees, regulation, and supported currencies across Binance, Kraken, and Coinbase.",
        },
      },
    ],
    relatedSlugs: ["dca", "position-size", "capital-gains-tax", "stock-average-price"],
  },
  {
    slug: "stock-average-price",
    category: "trading",
    title: { es: "Calculadora de Precio Promedio de Acciones", en: "Stock Average Cost Calculator" },
    shortDescription: {
      es: "Calcula tu precio promedio ponderado al comprar en varios lotes y tu ganancia/pérdida latente actual.",
      en: "Calculate weighted average share cost across multiple buy lots and unrealized P&L at current price.",
    },
    seoTitle: {
      es: "Calculadora de Precio Promedio de Acciones y Cripto (Por Lotes)",
      en: "Stock Average Price & Cost Basis Calculator (Multi-Lot)",
    },
    seoDescription: {
      es: "Ingresa tus compras parciales de acciones, ETFs o criptomonedas y calcula al instante tu precio promedio ponderado y P&L latente.",
      en: "Enter multiple buy orders for any stock, ETF, or crypto to calculate weighted average cost basis and unrealized P&L.",
    },
    answerSummary: {
      es: "Al promediar a la baja o escalar entradas en distintos precios, tu costo base real es el promedio ponderado por cantidad de títulos en cada lote.",
      en: "When scaling in or averaging down across prices, your true cost basis is the share-weighted average across all purchase lots.",
    },
    formula: "Precio_Promedio = Σ(Acciones_i × Precio_i) / Σ Acciones_i",
    formulaNote: {
      es: "Si ingresas el precio actual de mercado, calculamos automáticamente tu ganancia o pérdida latente en dinero y porcentaje.",
      en: "Add an optional current market price to see live unrealized dollar and percentage P&L.",
    },
    exampleText: {
      es: "Ejemplo: 10 acciones a $150 + 5 acciones a $180 → 15 acciones con costo promedio exacto de $160,00.",
      en: "Example: 10 shares at $150 + 5 shares at $180 → 15 total shares at an exact $160.00 average cost.",
    },
    keywords: "precio promedio acciones promediar a la baja costo base lotes stock average calculator",
    fields: [
      { name: "current_price", label: { es: "Precio actual de mercado (opcional)", en: "Current market price (optional)" }, type: "decimal", defaultValue: "175", optional: true },
      {
        name: "lots",
        label: { es: "Lotes comprados (cantidad y precio)", en: "Purchase lots (quantity and price)" },
        type: "list_objects",
        defaultValue: [
          { shares: "10", price: "150" },
          { shares: "5", price: "180" },
          { shares: "8", price: "140" },
        ],
        listFields: [
          { name: "shares", label: { es: "Cantidad", en: "Shares/Units" }, type: "decimal", defaultValue: "10" },
          { name: "price", label: { es: "Precio compra", en: "Buy price" }, type: "decimal", defaultValue: "100" },
        ],
      },
    ],
    kpis: [
      { key: "average_price", label: { es: "Precio promedio ponderado", en: "Weighted average price" }, format: "decimal", highlight: true },
      { key: "total_shares", label: { es: "Unidades totales", en: "Total shares/units" }, format: "decimal" },
      { key: "total_cost", label: { es: "Costo total invertido", en: "Total cost basis" }, format: "currency" },
      { key: "unrealized_pnl", label: { es: "P&L latente", en: "Unrealized P&L" }, format: "currency", highlight: true },
      { key: "unrealized_pnl_percent", label: { es: "P&L latente (%)", en: "Unrealized P&L (%)" }, format: "percent" },
    ],
    faqs: [
      {
        question: { es: "¿Cuál es la diferencia con la calculadora DCA?", en: "How is this different from the DCA calculator?" },
        answer: {
          es: "DCA simula aportes fijos en dinero cada periodo; Precio Promedio permite ingresar cantidades exactas y precios distintos de cada compra real.",
          en: "DCA assumes fixed dollar deposits per period; Average Cost handles arbitrary share quantities and prices per order.",
        },
      },
      {
        question: { es: "¿Sirve para promediar a la baja en criptomonedas?", en: "Does it work for averaging down in crypto?" },
        answer: {
          es: "Sí, admite cantidades fraccionarias hasta 8 decimales como 0.025 BTC o 1.5 ETH.",
          en: "Yes, it supports fractional quantities up to 8 decimal places such as 0.025 BTC or 1.5 ETH.",
        },
      },
      {
        question: { es: "¿Puedo hacer seguimiento automático de mis compras en FivalHub?", en: "Can FivalHub track my purchases automatically?" },
        answer: {
          es: "Sí, en el módulo de Portafolios registras tus transacciones BUY/SELL y FivalHub recalcula tu costo promedio y P&L automáticamente.",
          en: "Yes—log BUY/SELL transactions in FivalHub Portfolios and your weighted cost basis and P&L update automatically.",
        },
      },
    ],
    relatedSlugs: ["dca", "crypto-profit", "capital-gains-tax", "position-size"],
  },
  {
    slug: "risk-of-ruin",
    category: "trading",
    title: { es: "Esperanza Matemática y Criterio de Kelly", en: "Trading Expectancy & Kelly Criterion Calculator" },
    shortDescription: {
      es: "Evalúa si tu estrategia tiene ventaja estadística positiva, Profit Factor y porcentaje óptimo de Kelly.",
      en: "Measure statistical trading edge, expectancy per trade, Profit Factor, and Full / Half Kelly sizing.",
    },
    seoTitle: {
      es: "Calculadora de Esperanza Matemática, Profit Factor y Criterio de Kelly",
      en: "Trading Expectancy, Profit Factor & Kelly Criterion Calculator",
    },
    seoDescription: {
      es: "Comprueba si tu tasa de acierto y ratio riesgo/beneficio generan esperanza matemática positiva y calcula el tamaño óptimo de Kelly.",
      en: "Verify whether your win rate and reward/risk produce positive expectancy, Profit Factor, and optimal Full or Half Kelly stake.",
    },
    answerSummary: {
      es: "Determina cuánto esperas ganar en promedio por cada operación y qué porcentaje máximo de capital sugiere el Criterio de Kelly sin arriesgar la ruina.",
      en: "Quantifies average expected profit per trade, Profit Factor, and mathematically optimal Kelly sizing to avoid over-betting.",
    },
    formula: "E = (p × Ganancia) − ((1−p) × Pérdida)   |   Kelly% = [p − (1−p) / (W/L)] × 100",
    formulaNote: {
      es: "En la práctica profesional se utiliza Medio Kelly (Half Kelly) o un cuarto de Kelly para suavizar drawdowns.",
      en: "Professional traders commonly use Half Kelly or Quarter Kelly to dramatically reduce equity curve drawdowns.",
    },
    exampleText: {
      es: "Ejemplo: 55% win rate con ganancia media $200 y pérdida media $100 → Esperanza +$65/trade, Profit Factor 2,44 y Medio Kelly 16,25%.",
      en: "Example: 55% win rate with $200 avg win and $100 avg loss → +$65 expectancy, 2.44 Profit Factor, and 16.25% Half Kelly.",
    },
    keywords: "esperanza matematica criterio kelly profit factor trading riesgo ruina expectancy",
    fields: [
      { name: "win_rate_percent", label: { es: "Tasa de acierto — Win Rate (%)", en: "Win rate (%)" }, type: "decimal", defaultValue: "55" },
      { name: "average_win_amount", label: { es: "Ganancia promedio por trade ganador", en: "Average winning trade" }, type: "decimal", defaultValue: "200" },
      { name: "average_loss_amount", label: { es: "Pérdida promedio por trade perdedor", en: "Average losing trade" }, type: "decimal", defaultValue: "100" },
      { name: "risk_per_trade_percent", label: { es: "Tu riesgo actual por operación (%)", en: "Your current risk per trade (%)" }, type: "decimal", defaultValue: "1.5" },
    ],
    kpis: [
      { key: "expectancy_per_trade", label: { es: "Esperanza por trade", en: "Expectancy per trade" }, format: "currency", highlight: true },
      { key: "profit_factor", label: { es: "Profit Factor", en: "Profit Factor" }, format: "decimal", highlight: true },
      { key: "reward_to_risk_ratio", label: { es: "Ratio Beneficio/Riesgo", en: "Reward/Risk" }, format: "decimal" },
      { key: "half_kelly_percent", label: { es: "Medio Kelly (prudente)", en: "Half Kelly (prudent)" }, format: "percent" },
      { key: "full_kelly_percent", label: { es: "Kelly completo (máximo)", en: "Full Kelly (ceiling)" }, format: "percent" },
      { key: "edge_status", label: { es: "Diagnóstico", en: "Edge status" }, format: "text" },
    ],
    faqs: [
      {
        question: { es: "¿Qué significa un Profit Factor mayor a 1.5?", en: "What does a Profit Factor above 1.5 mean?" },
        answer: {
          es: "Significa que por cada $1 perdido en operaciones negativas, tu estrategia genera $1,50 o más en operaciones ganadoras.",
          en: "It means for every $1 lost on losing trades, your system generates $1.50 or more on winning trades.",
        },
      },
      {
        question: { es: "¿Por qué casi nadie opera con Kelly Completo?", en: "Why do most traders avoid Full Kelly?" },
        answer: {
          es: "Kelly completo maximiza el crecimiento teórico pero genera drawdowns muy severos y asume probabilidades exactas; Medio Kelly logra ~75% del crecimiento con la mitad de volatilidad.",
          en: "Full Kelly causes deep drawdowns and assumes exact probabilities; Half Kelly captures ~75% of theoretical growth with half the volatility.",
        },
      },
      {
        question: { es: "¿Qué pasa si mi esperanza es negativa?", en: "What if my expectancy is negative?" },
        answer: {
          es: "Indica que a largo plazo el sistema pierde dinero sin importar el tamaño de posición; debes mejorar el ratio beneficio/riesgo o la selección de entradas.",
          en: "No position-sizing formula can rescue negative expectancy; improve trade selection or reward-to-risk before deploying capital.",
        },
      },
    ],
    relatedSlugs: ["position-size", "crypto-profit", "investment-return", "break-even"],
  },

  // ==================== 6. BUSINESS, SALARY & TAXES (5) ====================
  {
    slug: "break-even",
    category: "business",
    title: { es: "Calculadora de Punto de Equilibrio (Break-Even)", en: "Break-Even Point Calculator" },
    shortDescription: {
      es: "Calcula cuántas unidades e ingresos necesita tu negocio para cubrir costos fijos y empezar a ganar.",
      en: "Find the exact unit sales and revenue required to cover fixed costs and reach profitability.",
    },
    seoTitle: {
      es: "Calculadora de Punto de Equilibrio en Unidades y Ventas Online",
      en: "Break-Even Analysis Calculator (Units & Revenue) Online",
    },
    seoDescription: {
      es: "Calcula margen de contribución unitario, punto de equilibrio en unidades y ventas mínimas mensuales para cualquier emprendimiento o producto.",
      en: "Compute unit contribution margin, break-even units, and minimum revenue needed for any product or business.",
    },
    answerSummary: {
      es: "El punto de equilibrio indica el volumen mínimo de ventas en el que tus ingresos igualan exactamente la suma de costos fijos y variables.",
      en: "Break-even point is the exact sales volume where total revenue equals total fixed plus variable costs (zero profit, zero loss).",
    },
    formula: "Unidades_PE = Costos_Fijos / (Precio_Unitario − Costo_Variable_Unitario)",
    formulaNote: {
      es: "El precio de venta debe ser estrictamente mayor al costo variable unitario para tener margen de contribución positivo.",
      en: "Selling price must strictly exceed variable unit cost to generate a positive contribution margin.",
    },
    exampleText: {
      es: "Ejemplo: costos fijos de $12.000, costo variable $20 y precio $50 → margen unitario $30 y punto de equilibrio en 400 unidades ($20.000).",
      en: "Example: $12,000 fixed costs, $20 variable cost, $50 price → $30 contribution margin and 400 units ($20,000 revenue) to break even.",
    },
    keywords: "punto equilibrio break even costos fijos variables emprendimiento negocio ventas",
    fields: [
      { name: "fixed_costs", label: { es: "Costos fijos totales", en: "Total fixed costs" }, type: "decimal", defaultValue: "12000" },
      { name: "variable_cost_per_unit", label: { es: "Costo variable por unidad", en: "Variable cost per unit" }, type: "decimal", defaultValue: "20" },
      { name: "price_per_unit", label: { es: "Precio de venta por unidad", en: "Selling price per unit" }, type: "decimal", defaultValue: "50" },
    ],
    kpis: [
      { key: "break_even_units", label: { es: "Unidades de equilibrio", en: "Break-even units" }, format: "decimal", highlight: true },
      { key: "break_even_revenue", label: { es: "Ventas de equilibrio", en: "Break-even revenue" }, format: "currency", highlight: true },
      { key: "contribution_margin_per_unit", label: { es: "Margen contribución / u", en: "Contribution margin / unit" }, format: "currency" },
      { key: "contribution_margin_ratio_percent", label: { es: "Ratio de margen", en: "Margin ratio" }, format: "percent" },
    ],
    faqs: [
      {
        question: { es: "¿Qué ejemplos cuentan como costos fijos?", en: "What counts as fixed costs?" },
        answer: {
          es: "Arriendo, nómina fija, suscripciones de software, servidores y seguros que pagas independientemente de cuántas unidades vendas.",
          en: "Rent, salaried payroll, software subscriptions, hosting, and insurance that remain constant regardless of sales volume.",
        },
      },
      {
        question: { es: "¿Cómo bajar el punto de equilibrio de un negocio?", en: "How can I lower my break-even point?" },
        answer: {
          es: "Reduciendo costos fijos, negociando mejores costos variables con proveedores o ajustando el precio para aumentar el margen de contribución.",
          en: "Reduce fixed overhead, negotiate lower variable supplier costs, or raise unit price to widen contribution margin.",
        },
      },
      {
        question: { es: "¿Cómo calculo mi margen y markup?", en: "How do I compute profit margin and markup?" },
        answer: {
          es: "Usa nuestra Calculadora de Margen de Ganancia y Markup para fijar precios sin confundir ambos porcentajes.",
          en: "Use our Profit Margin & Markup Calculator to price products without confusing margin with markup.",
        },
      },
    ],
    relatedSlugs: ["profit-margin", "vat-tax", "hourly-salary", "loan"],
  },
  {
    slug: "profit-margin",
    category: "business",
    title: { es: "Calculadora de Margen de Ganancia y Markup", en: "Profit Margin & Markup Calculator" },
    shortDescription: {
      es: "Calcula utilidad bruta, margen bruto %, markup %, utilidad neta y margen neto después de gastos e impuestos.",
      en: "Compute gross profit, gross margin %, markup %, net profit, and net margin after operating expenses and taxes.",
    },
    seoTitle: {
      es: "Calculadora de Margen de Ganancia Bruto, Neto y Markup Online",
      en: "Profit Margin & Markup Calculator (Gross & Net Margin)",
    },
    seoDescription: {
      es: "Evita confundir margen con markup: calcula utilidad bruta, margen %, recargo sobre costo y margen neto tras impuestos al instante.",
      en: "Never confuse margin with markup: calculate gross profit, gross margin %, markup %, and after-tax net margin instantly.",
    },
    answerSummary: {
      es: "El margen se calcula sobre el precio de venta (ingreso) mientras el markup se calcula sobre el costo; aquí obtienes ambos más el margen neto real.",
      en: "Margin is measured as a percentage of selling price (revenue), whereas markup is measured over cost; this tool computes both plus net margin.",
    },
    formula: "Margen_Bruto = (Ingreso − Costo) / Ingreso   |   Markup = (Ingreso − Costo) / Costo",
    formulaNote: {
      es: "Un markup del 50% sobre un costo de $100 da precio $150, pero equivale a un margen bruto del 33,33% (no 50%).",
      en: "A 50% markup on a $100 cost yields a $150 price, which is a 33.33% gross margin (not 50%).",
    },
    exampleText: {
      es: "Ejemplo: costo $60, precio $100, gastos $10 e impuesto 20% → Margen Bruto 40%, Markup 66,67% y Margen Neto 24%.",
      en: "Example: $60 cost, $100 revenue, $10 opex, 20% tax → 40% gross margin, 66.67% markup, and 24% net margin.",
    },
    keywords: "margen ganancia bruto neto markup precios comercio ecommerce profit margin",
    fields: [
      { name: "cost", label: { es: "Costo del producto / servicio (COGS)", en: "Cost of goods (COGS)" }, type: "decimal", defaultValue: "60" },
      { name: "revenue", label: { es: "Precio de venta / ingreso", en: "Selling price / revenue" }, type: "decimal", defaultValue: "100" },
      { name: "operating_expenses", label: { es: "Gastos operativos (envío, marketing)", en: "Operating expenses" }, type: "decimal", defaultValue: "10" },
      { name: "tax_rate_percent", label: { es: "Impuesto sobre renta (%)", en: "Income tax rate (%)" }, type: "decimal", defaultValue: "20" },
    ],
    kpis: [
      { key: "gross_margin_percent", label: { es: "Margen bruto", en: "Gross margin" }, format: "percent", highlight: true },
      { key: "markup_percent", label: { es: "Markup sobre costo", en: "Markup on cost" }, format: "percent", highlight: true },
      { key: "gross_profit", label: { es: "Utilidad bruta", en: "Gross profit" }, format: "currency" },
      { key: "net_profit", label: { es: "Utilidad neta", en: "Net profit" }, format: "currency" },
      { key: "net_margin_percent", label: { es: "Margen neto", en: "Net margin" }, format: "percent" },
    ],
    faqs: [
      {
        question: { es: "¿Cuál es el error más común al fijar precios?", en: "What is the most common pricing mistake?" },
        answer: {
          es: "Confundir margen con markup: aplicar 30% sobre el costo solo deja 23,08% de margen sobre la venta, lo cual puede devorar tu rentabilidad si das descuentos.",
          en: "Confusing margin with markup: adding 30% to cost only produces a 23.08% margin on sales, leaving thin room for discounts or ad spend.",
        },
      },
      {
        question: { es: "¿Debo ingresar el precio con o sin IVA?", en: "Should revenue include VAT / sales tax?" },
        answer: {
          es: "Usa siempre precios netos sin IVA/impuesto a las ventas, ya que ese impuesto se recauda para el Estado y no forma parte de tu ingreso real.",
          en: "Always use net pre-tax revenue because sales tax / VAT is collected on behalf of tax authorities, not earned profit.",
        },
      },
      {
        question: { es: "¿Qué margen neto es saludable?", en: "What net profit margin is considered healthy?" },
        answer: {
          es: "Varía por industria: 5%–10% en retail masivo, 15%–25% en servicios y 20%–40%+ en software SaaS.",
          en: "It varies by sector: 5%–10% in retail, 15%–25% in services, and 20%–40%+ in software/SaaS.",
        },
      },
    ],
    relatedSlugs: ["break-even", "vat-tax", "hourly-salary", "capital-gains-tax"],
  },
  {
    slug: "vat-tax",
    category: "business",
    title: { es: "Calculadora de IVA / Impuesto sobre Ventas", en: "VAT & Sales Tax Calculator" },
    shortDescription: {
      es: "Agrega o extrae el IVA / Sales Tax (19%, 21%, 16%, 10% o tasa libre) para obtener base neta e impuesto exacto.",
      en: "Add or remove VAT / Sales Tax (19%, 21%, 16%, or custom rate) to find exact net price, tax, and gross total.",
    },
    seoTitle: {
      es: "Calculadora de IVA Online (Agregar o Quitar IVA 19%, 21%, 16%)",
      en: "VAT & Sales Tax Calculator Online (Add or Remove Tax)",
    },
    seoDescription: {
      es: "Calcula rápidamente el valor neto, el monto del IVA y el total bruto agregando o extrayendo el impuesto de cualquier factura.",
      en: "Quickly calculate net base price, VAT/sales tax amount, and gross invoice total by adding or reverse-calculating tax.",
    },
    answerSummary: {
      es: "Permite tanto sumar el IVA a un precio base como discriminar (quitar) el IVA ya incluido en una factura final sin errores de cálculo inverso.",
      en: "Both adds sales tax / VAT to a net price and reverse-extracts embedded tax from a tax-inclusive gross total.",
    },
    formula: "Sumar: Bruto = Neto × (1 + t)   |   Quitar: Neto = Bruto / (1 + t)",
    formulaNote: {
      es: "Para extraer el 19% de IVA de un total con IVA incluido, se divide entre 1,19 (nunca se multiplica por 0,81).",
      en: "To remove 19% VAT from an inclusive total, divide by 1.19 (never multiply by 0.81).",
    },
    exampleText: {
      es: "Ejemplo: $1.190 con IVA del 19% incluido → Base neta $1.000,00 + IVA $190,00.",
      en: "Example: $1,190 inclusive of 19% VAT → Net base $1,000.00 + Tax $190.00.",
    },
    keywords: "iva impuesto ventas facturacion quitar iva agregar iva 19 21 16 vat sales tax",
    fields: [
      { name: "amount", label: { es: "Monto", en: "Amount" }, type: "decimal", defaultValue: "1000" },
      { name: "tax_rate_percent", label: { es: "Tasa de IVA / Impuesto (%)", en: "VAT / Sales tax rate (%)" }, type: "decimal", defaultValue: "19" },
      {
        name: "mode",
        label: { es: "Operación", en: "Calculation mode" },
        type: "select",
        defaultValue: "add",
        options: [
          { value: "add", label: { es: "Agregar impuesto (Neto → Bruto)", en: "Add tax (Net → Gross)" } },
          { value: "remove", label: { es: "Quitar impuesto (Bruto → Neto)", en: "Remove tax (Gross → Net)" } },
        ],
      },
    ],
    kpis: [
      { key: "net_amount", label: { es: "Base neta (sin IVA)", en: "Net amount (excl. tax)" }, format: "currency", highlight: true },
      { key: "tax_amount", label: { es: "Valor del impuesto", en: "Tax amount" }, format: "currency", highlight: true },
      { key: "gross_amount", label: { es: "Total bruto (con IVA)", en: "Gross total (incl. tax)" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Por qué quitar el 19% NO equivale a restar el 19% del total?", en: "Why is removing 19% VAT not the same as subtracting 19%?" },
        answer: {
          es: "Porque el 19% se calculó sobre la base original más pequeña. Si a $1.190 le restas el 19% obtendrías $963,90 en vez de los $1.000 reales.",
          en: "Because 19% was added onto the smaller net base. Subtracting 19% from $1,190 gives $963.90 instead of the exact $1,000.00 base.",
        },
      },
      {
        question: { es: "¿Qué tasas de IVA son las más comunes?", en: "What are common standard VAT rates?" },
        answer: {
          es: "Colombia 19%, España 21%, México 16%, Chile 19%, Perú 18%, Alemania 19%, Reino Unido 20%; en EE. UU. el Sales Tax varía por estado (0%–10%).",
          en: "Colombia 19%, Spain 21%, Mexico 16%, Chile 19%, UK 20%, Germany 19%; U.S. sales tax varies by state (0%–10%).",
        },
      },
      {
        question: { es: "¿Los resultados tienen redondeo contable exacto?", en: "Are invoice totals rounded cleanly?" },
        answer: {
          es: "Sí, cada monto se calcula con Decimal y redondeo financiero estándar HALF_UP a 2 decimales.",
          en: "Yes, every value uses exact Decimal arithmetic with standard HALF_UP financial rounding to 2 decimals.",
        },
      },
    ],
    relatedSlugs: ["profit-margin", "break-even", "capital-gains-tax", "hourly-salary"],
  },
  {
    slug: "capital-gains-tax",
    category: "business",
    title: { es: "Calculadora de Impuesto sobre Ganancias de Capital", en: "Capital Gains Tax Calculator" },
    shortDescription: {
      es: "Calcula tu base de costo con comisiones, ganancia gravable, impuesto estimado y beneficio neto después de impuestos.",
      en: "Calculate cost basis with brokerage fees, taxable gain, estimated tax owed, and after-tax net profit.",
    },
    seoTitle: {
      es: "Calculadora de Impuesto sobre Ganancias de Capital (Acciones, ETFs y Cripto)",
      en: "Capital Gains Tax Calculator Online (Stocks, ETFs & Crypto)",
    },
    seoDescription: {
      es: "Simula el impuesto sobre ganancias de capital al vender acciones, ETFs o criptomonedas descontando comisiones de bróker y calculando tu ROI neto.",
      en: "Estimate capital gains taxes on stock, ETF, or crypto sales including brokerage fees and after-tax ROI.",
    },
    answerSummary: {
      es: "Determina la utilidad neta real que te queda en el bolsillo al vender una inversión después de comisiones e impuestos sobre plusvalía.",
      en: "Calculates exact take-home profit when selling an investment after deducting brokerage commissions and capital gains taxes.",
    },
    formula: "Ganancia_Gravable = (Venta × Cant) − (Compra × Cant + Comisiones)   |   Impuesto = max(0, Ganancia) × Tasa",
    formulaNote: {
      es: "Verifica la tasa aplicable en tu país según si la tenencia fue de corto plazo (<1 o <2 años) o largo plazo.",
      en: "Use your applicable short-term or long-term capital gains tax bracket depending on holding period and country.",
    },
    exampleText: {
      es: "Ejemplo: 20 acciones compradas a $100 y vendidas a $150 ($10 comisión, 15% impuesto) dejan $841,50 netos (+41,87% ROI neto).",
      en: "Example: 20 shares bought at $100 and sold at $150 ($10 fees, 15% tax) net $841.50 profit (+41.87% after-tax ROI).",
    },
    keywords: "ganancias capital impuestos acciones etf venta plusvalia capital gains tax",
    fields: [
      { name: "buy_price", label: { es: "Precio de compra", en: "Buy price" }, type: "decimal", defaultValue: "100" },
      { name: "sell_price", label: { es: "Precio de venta", en: "Sell price" }, type: "decimal", defaultValue: "150" },
      { name: "quantity", label: { es: "Cantidad de acciones / unidades", en: "Quantity (shares/units)" }, type: "decimal", defaultValue: "20" },
      { name: "fees", label: { es: "Comisiones totales de bróker", en: "Total brokerage fees" }, type: "decimal", defaultValue: "10" },
      { name: "tax_rate_percent", label: { es: "Tasa de impuesto (%)", en: "Capital gains tax rate (%)" }, type: "decimal", defaultValue: "15" },
    ],
    kpis: [
      { key: "net_after_tax_profit", label: { es: "Ganancia neta tras impuestos", en: "After-tax net profit" }, format: "currency", highlight: true },
      { key: "tax_owed", label: { es: "Impuesto estimado", en: "Estimated tax owed" }, format: "currency", highlight: true },
      { key: "taxable_gain", label: { es: "Ganancia gravable", en: "Taxable gain" }, format: "currency" },
      { key: "after_tax_roi_percent", label: { es: "ROI neto", en: "After-tax ROI" }, format: "percent" },
    ],
    faqs: [
      {
        question: { es: "¿Cuándo se genera el impuesto de ganancia de capital?", en: "When are capital gains taxes triggered?" },
        answer: {
          es: "En la mayoría de países solo al materializar (vender) el activo con ganancia; las plusvalías no realizadas normalmente no tributan hasta vender.",
          en: "In most jurisdictions, taxes apply only upon realizing (selling) a gain; unrealized paper gains remain untaxed until sold.",
        },
      },
      {
        question: { es: "¿Las comisiones de compra y venta reducen la base gravable?", en: "Do brokerage fees reduce taxable gain?" },
        answer: {
          es: "Generalmente sí, al sumarse al costo de adquisición o restarse del valor neto de venta, reduciendo la ganancia sujeta a impuesto.",
          en: "Typically yes—commissions increase cost basis or reduce net proceeds, lowering taxable capital gain.",
        },
      },
      {
        question: { es: "¿Qué tasa aplica en EE. UU., España o Colombia?", en: "What rates apply across major countries?" },
        answer: {
          es: "EE. UU. largo plazo: 0%/15%/20%; España ahorro: 19%–28%; Colombia ganancia ocasional (>2 años): 15%. Consulta siempre tu normativa fiscal vigente.",
          en: "U.S. long-term: 0%/15%/20%; Spain savings tax: 19%–28%; Colombia (>2 yrs): 15%. Always verify with your local tax advisor.",
        },
      },
    ],
    relatedSlugs: ["investment-return", "crypto-profit", "real-return", "stock-average-price"],
  },
  {
    slug: "hourly-salary",
    category: "business",
    title: { es: "Conversor de Salario (Hora ↔ Mes ↔ Año)", en: "Salary & Hourly Rate Converter" },
    shortDescription: {
      es: "Convierte cualquier sueldo o tarifa freelance entre hora, quincena, mes y año en bruto y neto tras deducciones.",
      en: "Convert any wage or freelance rate between hourly, biweekly, monthly, and annual gross and after-tax net pay.",
    },
    seoTitle: {
      es: "Conversor de Salario por Hora, Mes y Año (Bruto y Neto)",
      en: "Salary to Hourly Wage Converter (Gross & Net Pay Calculator)",
    },
    seoDescription: {
      es: "Calcula cuánto ganas por hora, quincena, mes y año en bruto y neto descontando impuestos y aportes de seguridad social.",
      en: "Convert between hourly, weekly, biweekly, monthly, and annual salary with estimated after-tax net pay.",
    },
    answerSummary: {
      es: "Equilibra ofertas laborales y tarifas freelance convirtiendo al instante entre valor por hora, salario mensual, quincenal y anual bruto/neto.",
      en: "Compare job offers and freelance rates effortlessly by converting across hourly, biweekly, monthly, and annual gross and net pay.",
    },
    formula: "Anual = Tarifa_Hora × Horas_Semana × Semanas_Año   |   Neto = Bruto × (1 − Deducciones%)",
    formulaNote: {
      es: "Con 40 horas/semana y 52 semanas/año el estándar es 2.080 horas anuales; ajústalo si trabajas 44–48 h o tomas semanas sin pago.",
      en: "Standard full-time is 40 hrs/week × 52 weeks = 2,080 hours/year; adjust for paid/unpaid weeks or local workweeks.",
    },
    exampleText: {
      es: "Ejemplo: $5.000/mes (40 h/sem, 18% deducciones) = $60.000/año bruto, $28,85/hora bruto y $4.100/mes neto.",
      en: "Example: $5,000/month (40 hrs/wk, 18% deductions) = $60,000/yr gross, $28.85/hr gross, and $4,100/mo net.",
    },
    keywords: "salario por hora sueldo mensual anual bruto neto freelance tarifa salary converter",
    fields: [
      { name: "amount", label: { es: "Monto de referencia", en: "Reference pay amount" }, type: "decimal", defaultValue: "5000" },
      {
        name: "period",
        label: { es: "Frecuencia del monto ingresado", en: "Input pay frequency" },
        type: "select",
        defaultValue: "monthly",
        options: [
          { value: "hourly", label: { es: "Por hora", en: "Hourly" } },
          { value: "weekly", label: { es: "Semanal", en: "Weekly" } },
          { value: "monthly", label: { es: "Mensual", en: "Monthly" } },
          { value: "annual", label: { es: "Anual", en: "Annual" } },
        ],
      },
      { name: "hours_per_week", label: { es: "Horas por semana", en: "Hours per week" }, type: "decimal", defaultValue: "40" },
      { name: "weeks_per_year", label: { es: "Semanas trabajadas / año", en: "Paid weeks / year" }, type: "decimal", defaultValue: "52" },
      { name: "deductions_percent", label: { es: "Impuestos y aportes (%)", en: "Taxes & deductions (%)" }, type: "decimal", defaultValue: "18" },
    ],
    kpis: [
      { key: "net_monthly", label: { es: "Mensual neto", en: "Net monthly" }, format: "currency", highlight: true },
      { key: "net_hourly", label: { es: "Por hora neto", en: "Net hourly" }, format: "currency", highlight: true },
      { key: "gross_hourly", label: { es: "Por hora bruto", en: "Gross hourly" }, format: "currency" },
      { key: "gross_monthly", label: { es: "Mensual bruto", en: "Gross monthly" }, format: "currency" },
      { key: "gross_annual", label: { es: "Anual bruto", en: "Gross annual" }, format: "currency" },
      { key: "net_annual", label: { es: "Anual neto", en: "Net annual" }, format: "currency" },
    ],
    faqs: [
      {
        question: { es: "¿Cómo calcular mi tarifa mínima por hora como freelance?", en: "How should freelancers price their hourly rate?" },
        answer: {
          es: "Reduce las semanas facturables (ej. 46–48 en vez de 52 para cubrir vacaciones/festivos) y añade tus costos de salud, pensión e impuestos en el porcentaje de deducciones.",
          en: "Lower billable weeks (e.g., 46–48 instead of 52 for PTO/holidays) and include self-employment taxes and benefits in deductions.",
        },
      },
      {
        question: { es: "¿Qué diferencia hay entre pago quincenal (biweekly) y bimensual?", en: "What is biweekly vs. semi-monthly pay?" },
        answer: {
          es: "Biweekly paga cada 2 semanas (26 pagos al año), mientras semi-monthly paga 2 veces al mes (24 pagos al año).",
          en: "Biweekly issues 26 paychecks per year (every 2 weeks), whereas semi-monthly issues 24 paychecks per year (twice per month).",
        },
      },
      {
        question: { es: "¿Cómo organizo mi sueldo neto mensual después?", en: "How should I allocate my net monthly salary?" },
        answer: {
          es: "Lleva tu 'Mensual neto' a nuestra Calculadora de Presupuesto 50/30/20 para estructurar necesidades, estilo de vida e inversión.",
          en: "Plug your Net Monthly result into our 50/30/20 Budget Calculator to plan essentials, lifestyle, and investing.",
        },
      },
    ],
    relatedSlugs: ["budget-50-30-20", "emergency-fund", "vat-tax", "break-even"],
  },
];
