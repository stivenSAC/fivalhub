# Especificación 01 — Arquitectura y Stack Tecnológico

## 1. Arquitectura General: Monolito Modular

FivalHub se construye inicialmente como un **monolito modular** con frontend y backend en repositorios independientes dentro del directorio contenedor `fivalhub/`.

| Capa | Tecnología | Responsabilidad |
|---|---|---|
| **Frontend** | Next.js (App Router) + TypeScript | Interfaz web SSR/CSR, i18n, SEO/GEO, visualización |
| **UI & Gráficos** | Tailwind CSS + shadcn/ui + Apache ECharts | Sistema de componentes y gráficos financieros |
| **Backend** | Python 3.12+ / Django + Django REST Framework | Lógica de negocio, permisos, orquestación |
| **Base de datos** | PostgreSQL 16 + extensión **TimescaleDB** | Persistencia relacional y series temporales |
| **Caché y Broker** | Redis 7 | Caché de cotizaciones/API, rate limiting, cola Celery |
| **Workers** | Celery + Celery Beat | Ingestión de datos, alertas, cálculos pesados, IA |
| **Proxy / Edge** | Nginx + Cloudflare | Proxy inverso, SSL, CDN, protección DDoS |
| **Almacenamiento** | S3 compatible (ej. Cloudflare R2 / MinIO local) | Reportes exportados, avatares, recursos estáticos |
| **Testing** | Pytest (backend) · Vitest (frontend) · Playwright (E2E) | Calidad automatizada |
| **CI/CD** | GitHub Actions + Docker / Docker Compose | Lint, tests, build, migraciones, despliegue |

---

## 2. Diagrama Lógico

```mermaid
flowchart TD
    A[Usuarios / Motores de Búsqueda / LLMs] --> B[Next.js Frontend]
    B -->|REST JSON /api/v1/ + HttpOnly Cookies| C[Nginx / Django REST API]

    C --> D[Auth & RBAC / Permisos]
    C --> E[Dominios Modulares]

    E --> F[(PostgreSQL + TimescaleDB)]
    E --> G[(Redis Cache)]
    E --> H[Data Engine]
    E --> I[AI Orchestrator]

    H --> J[Adaptadores de Proveedores Free]
    J --> K[Finnhub / Twelve Data / Alpha Vantage]
    J --> L[CoinGecko / Frankfurter / FRED / World Bank]
    J --> M[Fuentes RSS / SEC EDGAR]

    I --> N[Proveedor LLM Free Tier / Abstracto]
    I --> E

    O[Celery Workers & Beat] --> H
    O --> I
    O --> P[Alertas & Notificaciones]
```

---

## 3. Estructura de Repositorios

### 3.1. `fivalhub-frontend/`
```text
fivalhub-frontend/
├── public/
├── src/
│   ├── app/
│   │   ├── [locale]/              # Enrutamiento i18n (es, en) para SEO/GEO
│   │   │   ├── (public)/          # markets, instruments, calculators, economy, news, academy
│   │   │   └── (authenticated)/   # dashboard, portfolios, personal-finance, alerts, settings
│   │   ├── api/                   # Route handlers solo si se requiere BFF puntual
│   │   └── layout.tsx
│   ├── components/                # layout, navigation, charts, tables, financial, ui (shadcn)
│   ├── features/                  # auth, markets, instruments, portfolios, finance, intelligence
│   ├── hooks/
│   ├── lib/                       # api-client, formatters (Decimal/i18n), utils
│   ├── services/                  # wrappers tipados sobre el esquema OpenAPI
│   ├── schemas/                   # Zod schemas para formularios
│   ├── types/                     # openapi-generated.d.ts + tipos de dominio
│   └── i18n/                      # diccionarios es.json / en.json
├── tests/
├── Dockerfile
└── package.json (pnpm)
```

### 3.2. `fivalhub-backend/`
```text
fivalhub-backend/
├── config/
│   ├── settings/ (base.py, development.py, testing.py, production.py)
│   ├── urls.py
│   ├── celery.py
│   └── asgi.py / wsgi.py
├── apps/
│   ├── accounts/          # Auth, JWT cookies, verificación correo, MFA admin
│   ├── users/             # UserProfile, UserPreference
│   ├── subscriptions/     # Planes, capacidades y límites dinámicos
│   ├── markets/           # Market, Exchange, overview
│   ├── instruments/       # Instrument, InstrumentIdentifier
│   ├── market_data/       # Quote, HistoricalPrice, FXRate
│   ├── data_engine/       # DataProvider, DataIngestionJob, normalización, validación
│   ├── economic_data/     # EconomicIndicator, EconomicObservation
│   ├── news/              # NewsSource, NewsArticle
│   ├── calendar/          # EconomicEvent
│   ├── brokers/           # Directorio y comparador de brokers
│   ├── comparisons/       # Comparador de activos
│   ├── calculators/       # Funciones deterministas + SavedCalculation
│   ├── portfolios/        # Portfolio, PortfolioTransaction, PortfolioAsset
│   ├── personal_finance/  # FinancialAccount, PersonalTransaction, Budget, SavingsGoal
│   ├── alerts/            # Alert
│   ├── academy/           # Cursos, glosario, progreso
│   ├── intelligence/      # AI Orchestrator, conversaciones, registro de consumo
│   ├── notifications/     # Notification
│   └── audit/             # AuditLog inmutable
├── integrations/          # market_providers/, economic_providers/, news_providers/, ai_providers/
├── shared/                # permissions/, exceptions/, pagination/, validators/, enums/
└── tests/
```

**Regla de oro por app Django:**
- `views.py`: solo valida entrada (serializer), verifica permisos y delega. **Cero lógica de negocio.**
- `services.py`: lógica de negocio, transacciones atómicas (`@transaction.atomic`), cálculos.
- `selectors.py`: consultas complejas optimizadas (`select_related`, `prefetch_related`).

---

## 4. Decisiones Técnicas Clave (Autenticación y Contratos)

### 4.1. Autenticación: JWT en Cookies `HttpOnly`
- El backend emite `access_token` (vida corta, ej. 15 min) y `refresh_token` (rotativo, lista negra al rotar/cerrar sesión) almacenados en **cookies `HttpOnly`, `Secure`, `SameSite=Lax`**.
- **Dominios en producción:** `fivalhub.com` (frontend) y `api.fivalhub.com` (backend) con `SESSION_COOKIE_DOMAIN = ".fivalhub.com"` para que el SSR de Next.js pueda leer/enviar cookies de sesión de forma transparente.
- Protección **CSRF** obligatoria en mutaciones (`POST`, `PATCH`, `DELETE`).
- **MFA obligatorio** para cuentas con rol `Admin` y `Operador de datos`.

### 4.2. Sincronización de Contratos (OpenAPI → TypeScript)
- El backend usa **`drf-spectacular`** para generar `/api/v1/schema/` automáticamente desde los serializers y vistas.
- El frontend ejecuta **`openapi-typescript`** en CI/desarrollo para regenerar `src/types/api.d.ts`.
- Cualquier cambio en un endpoint rompe el build de TypeScript en CI si el frontend no se actualiza, eliminando errores de contrato silenciosos.

### 4.3. Seguridad y Privacidad
- Toda consulta sobre recursos privados (`Portfolio`, `PersonalTransaction`, `Alert`, `AIConversation`) valida `owner_id == request.user.id` mediante permisos de objeto en DRF.
- Rate limiting en API vía Redis (`DRF Throttling` + reglas Nginx/Cloudflare).
- `AuditLog` protegido contra `UPDATE`/`DELETE` a nivel de aplicación y permisos de base de datos.
