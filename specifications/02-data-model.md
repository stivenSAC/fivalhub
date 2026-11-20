# Especificación 02 — Diseño del Modelo de Datos

## 1. Convenciones Globales de Base de Datos

1. **Claves primarias:** `UUID` (v4 o v7 para mejor localidad de índices en PostgreSQL).
2. **Fechas y horas:** Siempre en **UTC** (`DateTimeField` con zona horaria).
3. **Números financieros:** Siempre `DecimalField` (ej. `max_digits=20, decimal_places=8` para cantidades/cripto y `decimal_places=4` o `6` para precios/FX). **Prohibido `FloatField`**.
4. **Monedas:** Códigos ISO 4217 de 3 caracteres (`USD`, `EUR`, `COP`, `MXN`).
5. **Trazabilidad:** `created_at` y `updated_at` en entidades principales; eliminación lógica (`deleted_at` / `is_active`) donde aplique auditoría.

---

## 2. Dominios del Modelo

### 2.1. Usuarios y Preferencias (`accounts`, `users`)
- **`User`**: `id (UUID)`, `email (único)`, `password`, `is_verified`, `is_active`, `role` (`USER`, `EDITOR`, `DATA_OPERATOR`, `ADMIN`), `date_joined`, `last_login`.
- **`UserProfile`**: `user_id`, `first_name`, `last_name`, `country_code`, `preferred_language` (`es`/`en`), `preferred_currency` (`USD`), `timezone`, `date_format`, `decimal_separator`.
- **`UserPreference`**: `user_id`, `ui_theme` (`light`/`dark`/`system`), `density_mode` (`essential`/`pro`), `dashboard_configuration (JSONB)`, `notification_preferences (JSONB)`.

### 2.2. Mercados e Instrumentos (`markets`, `instruments`)
- **`Market`**: `id`, `name`, `code`, `country_code`, `timezone`, `currency`, `is_active`.
- **`Exchange`**: `id`, `market_id`, `name`, `mic_code (ISO 10383)`, `website`, `timezone`, `is_active`.
- **`Instrument`**: `id`, `instrument_type` (`STOCK`, `ETF`, `FUND`, `BOND`, `CRYPTO`, `FOREX`, `COMMODITY`, `INDEX`, `REIT`), `name`, `slug (único para SEO)`, `description`, `country_code`, `currency`, `status`, `metadata (JSONB)`.
- **`InstrumentIdentifier`**: `id`, `instrument_id`, `identifier_type` (`TICKER`, `ISIN`, `FIGI`, `COINGECKO_ID`, `PROVIDER_SYMBOL`), `identifier_value`, `exchange_id (nullable)`, `provider_id (nullable)`.
  - *Restricción:* Único por `(identifier_type, identifier_value, exchange_id, provider_id)`. Nunca asumir que `TICKER` solo identifica un activo globalmente.

### 2.3. Datos Financieros y Series Temporales (`market_data`, `data_engine`)
> **Nota de rendimiento:** `Quote` e `HistoricalPrice` se configuran como **hypertables de TimescaleDB** (particionadas por `timestamp` / `market_timestamp`) con políticas de compresión para datos históricos antiguos.

- **`DataProvider`**: `id`, `name`, `code`, `category` (`MARKET`, `CRYPTO`, `FX`, `ECONOMIC`, `NEWS`, `AI`), `base_url`, `status`, `license_type`, `commercial_usage_allowed`, `redistribution_allowed`, `attribution_required`, `attribution_text`, `rate_limit_config (JSONB)`. *(Sin secretos en BD; las API keys van en variables de entorno).*
- **`Quote`**: `id`, `instrument_id`, `provider_id`, `price`, `currency`, `change`, `change_percent`, `volume`, `market_timestamp`, `received_timestamp`, `data_status` (`REALTIME`, `DELAYED`, `EOD`, `STALE`), `validation_status` (`VALID`, `REJECTED`, `SUSPECT`).
- **`HistoricalPrice`**: `id`, `instrument_id`, `provider_id`, `interval` (`1m`, `1h`, `1d`, `1wk`), `open`, `high`, `low`, `close`, `adjusted_close`, `volume`, `timestamp`.
  - *Restricción única:* `(instrument_id, provider_id, interval, timestamp)`.
- **`FXRate` (Nuevo — Clave para multimoneda):** `id`, `base_currency`, `quote_currency`, `rate (Decimal)`, `timestamp`, `provider_id`, `is_eod`.
  - Permite calcular el valor de portafolios y reportes en cualquier moneda base separando el retorno del activo del efecto tipo de cambio.
- **`DataIngestionJob`**: `id`, `provider_id`, `job_type`, `status`, `started_at`, `finished_at`, `records_processed`, `records_failed`, `error_summary`.

### 2.4. Economía, Noticias y Calendario (`economic_data`, `news`, `calendar`)
- **`EconomicIndicator`**: `id`, `name`, `code`, `country_code`, `unit`, `frequency`, `source_id`, `description`.
- **`EconomicObservation`**: `id`, `indicator_id`, `period_date`, `value`, `publication_date`, `revision_date`, `source_id`. *(Distingue fecha del periodo económico vs. fecha de publicación real).*
- **`NewsSource`**: `id`, `name`, `website`, `license_type`, `attribution_required`, `status`.
- **`NewsArticle`**: `id`, `source_id`, `title`, `summary`, `original_url`, `published_at`, `language`, `category`, `content_hash`, `related_instruments (M2M)`. *(Nunca almacenar ni redistribuir texto completo sin licencia).*
- **`EconomicEvent`**: `id`, `country_code`, `title`, `category`, `importance` (`LOW`, `MEDIUM`, `HIGH`), `scheduled_at (UTC)`, `previous_value`, `consensus_value`, `actual_value`, `currency`, `source_id`.

### 2.5. Portafolios (`portfolios`)
- **`Portfolio`**: `id`, `owner_id`, `name`, `portfolio_type` (`VIRTUAL`, `PERSONAL`), `base_currency`, `initial_cash`, `description`, `benchmark_instrument_id`, `is_active`.
- **`PortfolioTransaction`**: `id`, `portfolio_id`, `instrument_id (nullable para DEPOSIT/WITHDRAWAL)`, `transaction_type` (`BUY`, `SELL`, `DIVIDEND`, `DEPOSIT`, `WITHDRAWAL`, `FEE`, `SPLIT_ADJUSTMENT`), `quantity`, `unit_price`, `currency`, `commission`, `exchange_rate_to_base`, `transaction_date`, `notes`.
  - *Regla:* Es la **fuente de verdad**. Las ventas validan que la posición disponible sea suficiente (salvo soporte explícito de cortos).
- **`PortfolioAsset` (Proyección calculada):** `id`, `portfolio_id`, `instrument_id`, `quantity`, `average_cost`, `invested_amount`, `realized_pnl`, `updated_at`. Debe poder reconstruirse al 100% desde `PortfolioTransaction`.

### 2.6. Finanzas Personales (`personal_finance`)
- **`FinancialAccount`**: `id`, `owner_id`, `name`, `account_type` (`BANK`, `CASH`, `CREDIT_CARD`, `BROKER_CASH`, `LOAN`), `currency`, `initial_balance`, `is_active`.
- **`FinanceCategory`**: `id`, `owner_id (nullable para categorías del sistema)`, `name_es`, `name_en`, `category_type` (`INCOME`, `EXPENSE`), `icon`, `color`.
- **`PersonalTransaction` (Modelo Unificado):** `id`, `owner_id`, `transaction_type` (`INCOME`, `EXPENSE`, `TRANSFER`), `account_id`, `destination_account_id (solo si es TRANSFER)`, `category_id (nullable en TRANSFER)`, `amount (siempre > 0)`, `currency`, `exchange_rate (si cuentas tienen distinta moneda)`, `description`, `transaction_date`.
  - *Por qué unificado:* Evita descuadres contables al mover dinero entre cuentas propias o pagar tarjetas de crédito.
- **`Budget`**: `id`, `owner_id`, `category_id`, `amount`, `currency`, `period` (`MONTHLY`, `YEARLY`, `CUSTOM`), `start_date`, `end_date`.
- **`SavingsGoal`**: `id`, `owner_id`, `name`, `target_amount`, `current_amount`, `currency`, `target_date`, `status`.

### 2.7. Transversal (`alerts`, `calculators`, `intelligence`, `notifications`, `audit`)
- **`Favorite`**: `id`, `user_id`, `object_type` (`INSTRUMENT`, `NEWS`, `INDICATOR`), `object_id`, `created_at`.
- **`Alert`**: `id`, `user_id`, `instrument_id`, `condition_type` (`PRICE_ABOVE`, `PRICE_BELOW`, `CHANGE_PERCENT_UP`, `CHANGE_PERCENT_DOWN`), `threshold`, `currency`, `is_active`, `frequency` (`ONCE`, `DAILY`, `ALWAYS`), `last_triggered_at`.
- **`Notification`**: `id`, `user_id`, `notification_type`, `title`, `message`, `metadata (JSONB)`, `read_at`, `created_at`.
- **`SavedCalculation`**: `id`, `user_id`, `calculator_type`, `title`, `input_parameters (JSONB)`, `result (JSONB)`, `created_at`.
- **`AIConversation`** y **`AIMessage`**: `id`, `user_id`, `title`, `role` (`USER`, `ASSISTANT`, `TOOL`), `content`, `metadata (JSONB con fuentes, fechas y tokens)`, `created_at`.
- **`AuditLog`**: `id`, `actor_id`, `action`, `entity_type`, `entity_id`, `timestamp`, `ip_address`, `metadata (JSONB)`.
