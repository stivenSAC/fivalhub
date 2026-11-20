# FivalHub — Contexto Maestro del Proyecto

> **Propósito de este documento:** Servir como brújula estratégica, funcional y operativa para el equipo de desarrollo y para los agentes de IA que colaboren en el proyecto. Define qué es FivalHub, por qué existe, cómo se organiza el repositorio contenedor, qué se construye en cada versión y qué reglas no negociables rigen todo el desarrollo.

---

## 1. Visión y Propósito

**FivalHub** es un centro financiero web integral, bilingüe (español e inglés) y de cobertura global, diseñado para que tanto **personas sin conocimiento financiero previo** como **inversores avanzados** puedan consultar información de mercados, analizar instrumentos, gestionar sus portafolios y finanzas personales, y aprender con apoyo de inteligencia artificial determinista.

### El problema que resuelve
Hoy un usuario interesado en entender los mercados o controlar su dinero debe abrir decenas de pestañas dispersas: una web para cotizaciones, otra para fundamentales, otra para noticias, otra para macroeconomía, una hoja de cálculo para su portafolio y otra app para sus gastos personales. Además, la mayoría de las plataformas o son demasiado técnicas e intimidantes para principiantes, o demasiado superficiales para usuarios avanzados.

### Diferenciador clave de FivalHub
**Estructuración progresiva en un solo centro financiero:**
1. **Unificación real:** Mercados + Investigación + Portafolios + Finanzas Personales + Macroeconomía + Academia + IA conectados sobre un mismo motor de datos.
2. **Densidad dual (Híbrido):** Cada pantalla presenta primero la información limpia, clara y accionable (apta para principiantes), con un modo o capa expandible de **Vista Detallada / Pro** (ratios, drawdown, volatilidad, series históricas, métricas técnicas) para quien necesite profundidad sin cambiar de herramienta.
3. **IA conectada a datos reales (Cero alucinaciones):** El asistente no inventa precios ni calcula a ojo; consulta herramientas internas deterministas del Hub y cita fuente y fecha de actualización.

---

## 2. Estructura del Espacio de Trabajo (`fivalhub/`)

Esta carpeta actúa como **contenedor raíz (monorepo lógico / workspace)** del ecosistema FivalHub:

```text
fivalhub/
├── context.md                  # Este documento (visión, reglas, fases, arnés)
├── design.md                   # Sistema de diseño, paletas, UI/UX y reglas visuales
├── specifications/             # Especificaciones técnicas modulares por área
│   ├── 01-architecture.md      # Stack, monolito modular, repos, auth, OpenAPI
│   ├── 02-data-model.md        # Modelo relacional, TimescaleDB, FX, transacciones
│   ├── 03-api-contracts.md     # Convenciones REST /api/v1/ y endpoints
│   ├── 04-data-engine-and-free-providers.md  # Data Engine y APIs 100% gratuitas
│   ├── 05-ai-and-monetization.md             # AI Orchestrator, permisos y planes
│   └── 06-roadmap-and-acceptance.md          # Fases escalonadas y criterios AC-001..024
├── .agents/
│   └── skills/                 # Skills de anclaje y arnés para agentes IA y equipo
│       ├── README.md
│       ├── seo-geo-fintech/
│       ├── ui-craft-anti-slop/
│       ├── backend-django-drf/
│       ├── frontend-nextjs-ts/
│       ├── architecture-data-engine/
│       └── testing-financial-qa/
├── fivalhub-frontend/          # (Se creará en Fase 1) Next.js + TypeScript
└── fivalhub-backend/           # (Se creará en Fase 1) Python + Django + DRF
```

---

## 3. Equipo, Ritmo y Restricciones Reales

- **Modalidad:** Desarrollo en **equipo**, sin fecha límite rígida (*no time-boxed deadline*), priorizando calidad de ingeniería, arquitectura limpia y sostenibilidad.
- **Presupuesto inicial de APIs: \$0 (Free Tier Only).**
  - Todo el diseño de ingestión (`Data Engine`) e IA debe operar inicialmente sobre **APIs gratuitas** y fuentes abiertas, usando caché agresivo en Redis y persistencia histórica en PostgreSQL para minimizar llamadas externas.
  - Nunca se mostrará un dato retrasado o de fin de día (EOD) haciéndolo pasar por tiempo real. Toda fuente gratuita que exija atribución la recibirá de forma visible.

---

## 4. Escalonamiento Estratégico por Versiones

Aunque el documento maestro contempla 8 áreas y 20 módulos, intentar construirlo todo a la vez genera riesgo de parálisis. El desarrollo se escalona en versiones entregables y verificables:

| Versión | Fases incluidas | Objetivo de la versión | Módulos principales |
|---|---|---|---|
| **v0.1 — Fundación** | Fase 1 | Base técnica lista para equipo | Repositorios, Docker Compose, PostgreSQL + TimescaleDB, Redis, Auth (`HttpOnly` cookies), i18n (ES/EN), OpenAPI → TS, layout base y sistema de diseño. |
| **v1.0 — MVP Público** | Fases 2, 3 y 4 (parcial) | Centro de consulta financiera útil desde el día 1 sin registro obligatorio | **Data Engine** (proveedores gratuitos), **Mercados** (acciones, ETFs, cripto, divisas, índices), **Fichas de instrumentos**, **Comparador básico** y **Calculadoras deterministas** (top 6). |
| **v1.1 — Mi Espacio** | Fase 5 + resto Fase 4 | Retención y cuentas de usuario | **Portafolios** (virtual y personal separados), **Finanzas personales** (libro unificado + presupuestos + metas), favoritos, alertas y calculadoras completas (14). |
| **v1.2 — Contexto y Educación** | Fase 6 | Ecosistema completo de información | **Economía** (macro por país), **Noticias** (con fuente original), **Calendario económico**, **Directorio de Brokers** y **Academia financiera**. |
| **v2.0 — Inteligencia y Escala** | Fases 7 y 8 | Diferenciación con IA y sostenibilidad | **AI Orchestrator** (asistente con herramientas internas y free tiers), **Suscripciones** (Free vs. Premium en backend), afiliados y optimización/carga. |

---

## 5. Principios Arquitectónicos No Negociables

Cualquier humano o agente de IA que escriba código en FivalHub debe respetar estas 10 reglas:

1. **Monolito modular primero:** No dividir en microservicios hasta tener cuellos de botella medidos en producción.
2. **Backend como único puente externo:** El frontend (`Next.js`) **nunca** llama directamente a APIs financieras, económicas, de noticias o de IA. Todas las API keys viven en el backend.
3. **Cero `float` para dinero o cantidades:** Todo cálculo o almacenamiento monetario, de acciones o porcentajes usa `Decimal` / `DecimalField` (y en frontend strings decimales o librerías exactas para visualización).
4. **Identificadores globales desacoplados:** Un ticker (`AAPL`, `SAN`) no es único globalmente. Se usa `UUID` interno + `InstrumentIdentifier` (tipo + valor + bolsa/MIC + proveedor).
5. **Virtual ≠ Personal:** Los portafolios virtuales (simulación) y personales (patrimonio declarado) nunca se mezclan en métricas ni operaciones.
6. **Contratos tipados de punta a punta:** Django (`drf-spectacular`) genera el esquema OpenAPI; el frontend genera tipos TypeScript automáticamente desde él.
7. **Seguridad y permisos en backend:** Nunca implementar restricciones Free/Premium ni privacidad ocultando botones solo en el frontend. Toda vista privada valida propietario en backend.
8. **IA como orquestador, no como base de datos:** La IA explica y sintetiza usando únicamente datos recuperados de las herramientas del Hub; nunca inventa cotizaciones ni ejecuta cálculos financieros en lenguaje natural.
9. **Verdad y frescura de datos:** Si un proveedor falla o está retrasado, se muestra el timestamp real y el estado (`DELAYED`, `EOD`, `STALE`). Nunca se rellenan huecos con datos inventados.
10. **Arnés de Skills obligatorio:** Antes de implementar UI, endpoints, tests o SEO, consultar las skills definidas en `.agents/skills/`.

---

## 6. Convenciones de Colaboración e Idioma

- **Documentación y comunicación del equipo:** Español (por el momento).
- **Código fuente (símbolos, clases, variables, endpoints, commits):** Inglés técnico estándar (`PortfolioTransaction`, `/api/v1/instruments/`, `feat(markets): add ETF TER filter`).
- **Textos de interfaz (UI):** 100% internacionalizados desde el día 1 mediante diccionarios `i18n` (`es` y `en`), sin strings quemados en componentes.
