# Especificación 05 — Inteligencia Artificial, Permisos y Monetización

## 1. AI Orchestrator (Capa Agnóstica y Cero Alucinaciones)

La IA en FivalHub **no es un chatbot genérico**: es un orquestador conectado exclusivamente a herramientas internas verificadas.

### Reglas Estrictas de la IA
1. **Cero invención de datos:** Si una herramienta devuelve `null` o error, la IA debe decir explícitamente que el dato no está disponible en FivalHub en este momento.
2. **Cero matemáticas hechas por el LLM:** Cualquier cálculo de interés compuesto, ROI, CAGR o rendimiento de portafolio lo ejecuta código Python determinista (`calculators/services.py`).
3. **Citas obligatorias:** Toda respuesta factual incluye fuente y fecha del dato usado.
4. **Cumplimiento regulatorio:** Nunca dar recomendaciones personalizadas de compra/venta (*"compra AAPL ahora"*). Explicar escenarios, riesgos, métricas y conceptos educativos.
5. **Privacidad:** Las herramientas de portafolio y finanzas personales verifican `user_id` en el backend antes de ejecutarse.

### Herramientas Internas del Orquestador
- `get_instrument_quote(instrument_id)`
- `get_instrument_history(instrument_id, period)`
- `get_instrument_fundamentals(instrument_id)`
- `compare_instruments(instrument_ids, metrics, period)`
- `get_economic_indicator(country_code, indicator_code)`
- `search_news(query, instrument_id)`
- `get_portfolio_summary(portfolio_id)` *(requiere auth + ownership)*
- `calculate_compound_interest(...)` / `calculate_investment_return(...)`
- `explain_financial_concept(term, level)` *(nivel principiante o avanzado)*

### Estrategia Free Tier para IA (\$0 inicial)
- Adaptador abstracto en `integrations/ai_providers/` soportando **Google Gemini API (Free Tier)**, **Groq (Free Tier)** o modelos gratuitos en **OpenRouter**, con router por complejidad.
- Caché en Redis para explicaciones educativas frecuentes (`explain_financial_concept`).
- Registro obligatorio por petición: `provider`, `model`, `input_tokens`, `output_tokens`, `latency_ms`, `user_id`, `estimated_cost`.

---

## 2. Matriz de Roles y Permisos

| Módulo / Acción | Visitante | Gratuito (`FREE`) | Premium (`PRO`) | Editor | Admin / Operador |
|---|---|---|---|---|---|
| Mercados, Fichas, Economía, Noticias, Calendario | Sí | Sí | Sí | Sí | Sí |
| Academia pública | Sí | Sí | Sí | Gestión | Sí |
| Calculadoras básicas | Sí | Sí | Sí | Sí | Sí |
| Guardar cálculos y favoritos | No | Limitado | Ampliado | Sí | Sí |
| Portafolios (Virtual / Personal) | No | Limitado | Ilimitado / Pro | No | Soporte auditado |
| Finanzas personales | No | Sí (base) | Sí (reportes avanzados) | No | Acceso restringido |
| Alertas de mercado | No | Limitadas | Ampliadas | No | Gestión |
| Asistente IA | No (o demo estática) | Cuota diaria básica | Cuota amplia + análisis portafolio | Según permiso | Gestión |

---

## 3. Tabla Base Editable de Límites (`FREE` vs. `PRO`)

Estos valores se almacenan en base de datos (`subscriptions.Plan` y `PlanCapability`) para poder ajustarlos tras pruebas reales sin tocar código:

| Capacidad (`capability_code`) | Plan `FREE` (Base Inicial) | Plan `PRO` (Base Inicial) |
|---|---|---|
| `max_portfolios` | 2 (1 Virtual + 1 Personal) | Ilimitados |
| `max_transactions_per_portfolio` | 100 | Ilimitadas |
| `max_favorites` | 20 | 200 |
| `max_active_alerts` | 3 | 50 |
| `max_saved_calculations` | 10 | Ilimitados |
| `ai_queries_per_day` | 5 consultas/día (solo contexto público) | 50 consultas/día (incluye análisis de portafolio) |
| `export_reports` | CSV básico | CSV + PDF + reportes fiscales/rendimiento |
| `ads_enabled` | Moderada (no intrusiva, fuera de tablas) | Cero publicidad |
