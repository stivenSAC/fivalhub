# Especificación 04 — Data Engine y Estrategia de Proveedores Gratuitos (\$0)

## 1. Arquitectura del Data Engine

Con un presupuesto inicial de **\$0 para APIs**, el `Data Engine` es el componente más crítico de FivalHub. Su objetivo es **desacoplar la plataforma de cualquier proveedor** y **maximizar cada cuota gratuita mediante caché y persistencia local**.

### Pipeline de Ingestión
1. **Provider Registry:** Catálogo de proveedores activos, sus límites (`rate_limit_config`), horarios de mercado y reglas de licencia/atribución.
2. **Provider Adapters (`integrations/`):** Adaptadores independientes con interfaz común (`fetch_quote`, `fetch_history`, `fetch_fundamentals`).
3. **Ingestion Scheduler (Celery Beat):** Programa tareas por prioridad (activos más consultados o en watchlists primero; activos de cola larga en horario nocturno EOD).
4. **Normalization Service:** Convierte respuestas heterogéneas al esquema único de FivalHub (`Decimal`, UTC, ISO 4217).
5. **Validation Service:** Descarta precios negativos, saltos anómalos sin split (`>500%` en 1 tick sin evento) o timestamps futuros.
6. **Cache Manager (Redis) + Persistence (PostgreSQL/TimescaleDB):**
   - Toda consulta de usuario lee **primero Redis**, luego **PostgreSQL**.
   - **Ningún request HTTP de usuario dispara directamente una llamada a API externa** (salvo búsqueda puntual en frío con *single-flight lock* en Redis para evitar estampidas).

---

## 2. Catálogo Recomendado de Proveedores 100% Gratuitos (Fase Inicial)

> **Regla legal y de producto:** Se debe respetar estrictamente la atribución y los límites de cada tier gratuito, y mostrar siempre el estado real del dato (`DELAYED` o `EOD`).

| Categoría | Proveedor Gratuito | Qué cubre | Límites típicos Free Tier | Estrategia en FivalHub |
|---|---|---|---|---|
| **Acciones / ETFs EE. UU.** | **Finnhub** (Free) | Cotizaciones EE. UU., perfil empresa, noticias, calendario | ~60 llamadas/min | Rotación por watchlist + caché Redis (TTL 5–15 min en mercado abierto). |
| **Acciones / ETFs / Técnicos** | **Twelve Data** (Free) | Series históricas, ETFs e índices globales básicos | 800 créditos/día, 8/min | Carga histórica inicial bajo demanda + actualización EOD nocturna. |
| **Históricos / Fundamentales** | **Tiingo** / **Alpha Vantage** (Free) | Datos históricos EOD largos y fundamentales básicos | Tiingo: límite horario/mensual · AV: 25 req/día | Usar solo como respaldo o para enriquecer históricos EOD en batch nocturno. |
| **Filings / Fundamentales EE. UU.** | **SEC EDGAR API** | Estados financieros oficiales 10-K / 10-Q (EE. UU.) | 10 req/seg (con `User-Agent` declarado), **sin API key y sin costo** | Fuente primaria gratuita y oficial para fundamentales de empresas de EE. UU. |
| **Criptomonedas** | **CoinGecko** (Demo Free) + **Binance Public API** | Precios, market cap, volumen, velas OHLCV | CoinGecko: ~30/min, 10k/mes (requiere atribución) · Binance: público | Sync cada 5–10 min del Top 200 en Redis; atribución visible *"Powered by CoinGecko"*. |
| **Divisas (FX)** | **Frankfurter.app** (BCE) | Tipos de cambio diarios e históricos oficiales | **Sin API key, open source, gratuito** | Sync diario para alimentar `FXRate` y el conversor de divisas. |
| **Macroeconomía** | **FRED API** + **World Bank API** | PIB, inflación, tasas, desempleo global y EE. UU. | Gratuitas y abiertas (FRED requiere key gratuita) | Sync semanal/mensual según calendario de publicación oficial. |
| **Noticias** | **Feeds RSS oficiales** + **Finnhub News** | Titulares, resumen corto y enlace a fuente original | Según fuente | Solo título, resumen breve, fecha y enlace saliente (`target="_blank" rel="noopener"`). |

---

## 3. Política de Gestión de Fallos y Frescura

Cuando un proveedor gratuito alcanza su límite (`429 Too Many Requests`) o falla:
1. **Circuit Breaker en Redis:** Se pausa temporalmente el adaptador afectado (ej. 15 min) y se registra en `DataIngestionJob`.
2. **Degradación elegante:** Se sirve el último dato válido almacenado en PostgreSQL/TimescaleDB marcando `data_status = STALE` si excede su ventana de frescura.
3. **Transparencia en UI:** El frontend muestra el badge correspondiente (ej. `Último cierre · 19 Nov`) y **nunca** simula que el dato está en vivo.
4. **Fallback controlado:** Solo se cambia a un proveedor secundario si `InstrumentIdentifier` tiene mapeado el mismo activo en ambos proveedores y las monedas coinciden.
