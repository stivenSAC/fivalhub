---
name: ui-craft-anti-slop
description: Estándares de diseño visual de alta calidad para FivalHub. Previene interfaces genéricas de IA y aplica el modelo híbrido (Esencial vs. Detallado/Pro), Light Mode por defecto, paleta verde financiera y visualización con Apache ECharts.
---

# UI Craft & Anti-Slop — FivalHub

## 1. Reglas Anti-Plantilla Genérica (Obligatorio)
Nunca entregues una interfaz que parezca una plantilla estándar de IA:
- **Prohibido:** Gradientes neón morados/azules, sombras difusas exageradas, tarjetas decorativas vacías, iconos gigantes sin función, o "hero sections" comerciales dentro de vistas de trabajo.
- **Referentes reales:** La limpieza editorial y tipográfica de **Stripe / Wise**, combinada con la densidad inteligente y precisión tabular de **Koyfin / Linear**.
- **Tema:** Light Mode por defecto (`#F8FAFC` base, `#FFFFFF` superficie, `#0F766E` verde esmeralda primario), con soporte completo a Dark Mode (`#0B1117` base, `#131C26` superficie).

## 2. Implementación del Modelo Híbrido (Principiantes + Pro)
- Toda vista de datos complejos (Mercados, Ficha de Instrumento, Portafolio) debe respetar el estado `densityMode` (`essential` | `pro`):
  - **`essential` (Default):** Máximo 4–6 KPIs clave por bloque, tooltips explicativos en términos financieros, gráfico limpio de área/línea.
  - **`pro`:** Tablas densas multi-columna (`py-1.5 text-xs`), ratios completos, métricas de riesgo, gráfico de velas + volumen + indicadores en Apache ECharts.
- El usuario cambia entre modos con un toggle visible sin recargar la página.

## 3. Reglas Tipográficas y Numéricas
- Aplicar `font-variant-numeric: tabular-nums` en **todos** los precios, variaciones, fechas, porcentajes y celdas numéricas.
- Alinear siempre los números a la **derecha** (`text-right`) en tablas y los textos/tickers a la **izquierda**.
- Mostrar siempre el signo explícito en variaciones (`+1.42%`, `-0.85%`) junto con color semántico (`bullish` / `bearish`) **y** un indicador visual (flecha/icono) para accesibilidad (daltonismo).
- Si falta un dato, mostrar `—` o `N/D` con tooltip; **nunca** mostrar `0` o `NaN`.

## 4. Estados de Interfaz y Componentes
- Usar exclusivamente componentes de `shadcn/ui` extendidos con los tokens de `design.md`.
- **Skeletons exactos:** Todo estado de carga debe imitar las filas/columnas o dimensiones del gráfico real.
- **Frescura visible:** Cada precio o tabla de mercado debe incluir un micro-badge discreto con fuente y estado (`EOD`, `15m delay`, `STALE`).
