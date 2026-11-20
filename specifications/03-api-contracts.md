# Especificación 03 — Contratos API REST (`/api/v1/`)

## 1. Convenciones Globales

- **Prefijo base:** `/api/v1/`
- **Formato:** JSON UTF-8, fechas ISO 8601 en UTC (`2026-11-20T05:00:00Z`), UUIDs en identificadores.
- **Montos y decimales:** Serializados como **strings decimales** (`"150.25"`, `"0.00045120"`) para evitar pérdida de precisión en parsers JSON de JavaScript.
- **Documentación automática:** `drf-spectacular` expone `/api/v1/schema/` (OpenAPI 3.1) y `/api/v1/docs/` (Swagger/Redoc solo en dev/staging).

### Respuesta Paginada Estándar
```json
{
  "count": 120,
  "next": "/api/v1/instruments/?page=2&page_size=20",
  "previous": null,
  "results": []
}
```

### Respuesta de Error Normalizada
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Los datos enviados no son válidos.",
    "details": {
      "quantity": ["La cantidad debe ser mayor a cero."]
    }
  }
}
```

---

## 2. Catálogo de Endpoints por Dominio

### 2.1. Autenticación y Usuario (`accounts`, `users`)
| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| `POST` | `/auth/register/` | Público | Registro con email y contraseña |
| `POST` | `/auth/login/` | Público | Emite cookies `HttpOnly` (`access` + `refresh`) |
| `POST` | `/auth/logout/` | Autenticado | Invalida refresh token y limpia cookies |
| `POST` | `/auth/refresh/` | Cookie | Rota `access` y `refresh` token |
| `POST` | `/auth/verify-email/` | Público | Verifica token de correo |
| `POST` | `/auth/password/reset/` | Público | Solicita correo de recuperación |
| `POST` | `/auth/password/confirm/` | Público | Confirma nueva contraseña |
| `GET / PATCH` | `/users/me/` | Autenticado | Consulta/actualiza perfil y preferencias UI |

### 2.2. Mercados e Instrumentos (`markets`, `instruments`, `market_data`)
| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| `GET` | `/markets/` | Público | Lista de mercados activos |
| `GET` | `/markets/overview/` | Público | Resumen global (índices, FX, cripto, materias primas) |
| `GET` | `/exchanges/` | Público | Bolsas y códigos MIC |
| `GET` | `/instruments/` | Público | Búsqueda paginada (`country`, `exchange`, `type`, `currency`, `search`, `ordering`) |
| `GET` | `/instruments/{id_or_slug}/` | Público | Ficha del instrumento (soporta UUID o slug SEO) |
| `GET` | `/instruments/{id}/quote/` | Público | Última cotización con fuente, timestamp y `data_status` |
| `GET` | `/instruments/{id}/history/` | Público | Serie histórica (`interval`, `range` / `from`, `to`) |
| `GET` | `/instruments/{id}/fundamentals/` | Público | Métricas según `instrument_type` (N/D si no aplica) |
| `GET` | `/instruments/{id}/news/` | Público | Noticias vinculadas |

### 2.3. Comparadores y Calculadoras (`comparisons`, `calculators`)
| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| `POST` | `/comparisons/instruments/` | Público | Compara 2+ activos (valida métricas y moneda común) |
| `POST` | `/comparisons/brokers/` | Público | Compara brokers por país, comisiones y regulación |
| `POST` | `/calculators/compound-interest/` | Público | Cálculo determinista de interés compuesto |
| `POST` | `/calculators/loan/` | Público | Amortización de préstamos |
| `POST` | `/calculators/investment-return/` | Público | Rentabilidad, ROI y CAGR |
| `POST` | `/calculators/inflation/` | Público | Poder adquisitivo e inflación |
| `POST` | `/calculators/dividend/` | Público | Dividend yield y proyección |
| `POST` | `/calculators/dca/` | Público | Simulación Dollar-Cost Averaging |
| `GET / POST` | `/calculators/saved/` | Autenticado | Guardar y consultar simulaciones |

### 2.4. Portafolios y Finanzas Personales (`portfolios`, `personal_finance`)
| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| `GET / POST` | `/portfolios/` | Propietario | Lista/crea portafolios (`VIRTUAL` o `PERSONAL`) |
| `GET / PATCH / DELETE` | `/portfolios/{id}/` | Propietario | Detalle, edición o borrado lógico |
| `GET / POST` | `/portfolios/{id}/transactions/` | Propietario | Historial y registro de operaciones |
| `GET` | `/portfolios/{id}/positions/` | Propietario | Posiciones calculadas y costo promedio |
| `GET` | `/portfolios/{id}/performance/` | Propietario | Rendimiento realizado/no realizado y benchmark |
| `GET` | `/portfolios/{id}/allocation/` | Propietario | Distribución por activo, sector y moneda |
| `GET` | `/finance/summary/` | Propietario | Flujo de caja y patrimonio neto |
| `GET / POST` | `/finance/accounts/` | Propietario | Cuentas financieras |
| `GET / POST` | `/finance/transactions/` | Propietario | Movimientos (`INCOME`, `EXPENSE`, `TRANSFER`) |
| `GET / POST` | `/finance/budgets/` | Propietario | Presupuestos por categoría y periodo |
| `GET / POST` | `/finance/goals/` | Propietario | Metas de ahorro |

### 2.5. Economía, Noticias, Calendario, Alertas e IA
| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| `GET` | `/economy/countries/` | Público | Países con cobertura macro |
| `GET` | `/economy/indicators/` | Público | Indicadores macroeconómicos |
| `GET` | `/economy/indicators/{id}/history/` | Público | Serie histórica de observaciones |
| `GET` | `/news/` | Público | Listado con filtros y fuente original |
| `GET` | `/calendar/events/` | Público | Eventos macro, resultados y festivos |
| `GET / POST / DELETE` | `/favorites/` | Autenticado | Gestión de favoritos |
| `GET / POST / PATCH / DELETE` | `/alerts/` | Propietario | Alertas de precio/variación |
| `GET / PATCH` | `/notifications/` | Propietario | Centro de notificaciones |
| `POST` | `/intelligence/query/` | Según plan | Consulta al AI Orchestrator (devuelve texto, fuentes, fechas y limitaciones) |
| `GET / DELETE` | `/intelligence/conversations/` | Propietario | Historial de conversaciones IA |
