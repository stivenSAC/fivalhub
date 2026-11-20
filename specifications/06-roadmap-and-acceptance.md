# Especificación 06 — Hoja de Ruta Escalonada y Criterios de Aceptación

## 1. Hoja de Ruta por Versiones y Fases

### v0.1 — Fundación (Fase 1)
**Meta:** Infraestructura local/staging operativa y base de equipo lista.
- Repositorios `fivalhub-frontend` y `fivalhub-backend` + `docker-compose.yml` (Next.js, Django, PostgreSQL+TimescaleDB, Redis, Celery, Nginx).
- Autenticación completa (registro, verificación email, login con cookies `HttpOnly`, refresh rotativo, reset password).
- `UserProfile` + `UserPreference` (idioma ES/EN, moneda, tema Light/Dark, modo Esencial/Pro).
- Pipeline OpenAPI (`drf-spectacular`) → TypeScript (`openapi-typescript`).
- Layout principal (`design.md`) + `shadcn/ui` configurado con la paleta verde financiera.
- CI en GitHub Actions (lint + Pytest + Vitest).

**Definition of Done (v0.1):** Un desarrollador nuevo clona los repos, levanta Docker Compose, se registra, verifica correo, inicia sesión, cambia tema/idioma y ve el layout conectado al backend con CI en verde.

---

### v1.0 — MVP Público (Fases 2, 3 y 4 parcial)
**Meta:** Primer lanzamiento público útil sin necesidad de registro.
- **Data Engine:** Adaptadores gratuitos (Finnhub, Twelve Data, CoinGecko, Frankfurter, SEC EDGAR), caché Redis, `DataIngestionJob`, manejo de `DELAYED`/`EOD`/`STALE`.
- **Inicio y Mercados:** Dashboard global, listados paginados, búsqueda global (`Cmd+K`), filtros, watchlists en sesión/favoritos.
- **Fichas de Instrumentos:** Acciones, ETFs, Cripto, Divisas e Índices con **Modo Esencial** y **Modo Detallado/Pro** + gráficos Apache ECharts.
- **Comparador de Instrumentos** (2+ activos normalizados).
- **Top 6 Calculadoras deterministas:** Interés compuesto, Préstamos, ROI/CAGR, Inflación, Dividendos y DCA (con tests unitarios financieros).
- **SEO/GEO técnico:** Sitemaps dinámicos, metadata bilingüe (`es`/`en`), JSON-LD financiero.

---

### v1.1 — Mi Espacio y Retención (Fase 5 + resto Fase 4)
**Meta:** Motivar el registro de usuarios recurrentes.
- **Portafolios Virtuales y Personales** (separados estrictamente, reconstrucción desde `PortfolioTransaction`, `FXRate` histórico, benchmark).
- **Finanzas Personales:** Cuentas, libro unificado (`INCOME`/`EXPENSE`/`TRANSFER`), presupuestos y metas de ahorro.
- **Alertas y Notificaciones** (evaluadas por Celery Beat).
- **Calculadoras completas (14 herramientas)** + guardado en cuenta.

---

### v1.2 — Contexto y Educación (Fase 6)
**Meta:** Completar el ecosistema informativo para principiantes y avanzados.
- **Economía:** Indicadores macro (FRED / World Bank) por país y comparativa.
- **Noticias:** Agregación respetando licencias, atribución y enlace original.
- **Calendario Económico:** Eventos macro, resultados y festivos bursátiles en zona horaria del usuario.
- **Directorio y Comparador de Brokers.**
- **Academia Financiera:** Cursos, glosario interactivo (enlazado a tooltips del Modo Esencial) y progreso guardado.

---

### v2.0 — Inteligencia y Escala (Fases 7 y 8)
**Meta:** Diferenciación con IA y monetización sostenible.
- **AI Orchestrator:** Asistente contextual con herramientas internas deterministas y control de costos/cuotas.
- **Monetización:** Suscripciones (`FREE` vs. `PRO`) validadas en backend, pasarela de pagos, afiliados de brokers y publicidad moderada solo en plan gratuito.
- **Escala:** Pruebas de carga, optimización de TimescaleDB, observabilidad completa.

---

## 2. Criterios Globales de Aceptación (Matriz Maestra)

| ID | Criterio | Resultado esperado | Versión |
|---|---|---|---|
| AC-001 | Acceso público | Consultar módulos públicos sin registro | v1.0 |
| AC-002 | Registro | Crear y verificar cuenta por correo | v0.1 |
| AC-003 | Preferencias | Guardar idioma, moneda, tema y densidad | v0.1 |
| AC-004 | Búsqueda | Localizar instrumentos globales disponibles | v1.0 |
| AC-005 | Mercados | Consultar datos con fuente, moneda y fecha | v1.0 |
| AC-006 | Históricos | Consultar series y periodos | v1.0 |
| AC-007 | Instrumentos | Mostrar fichas por categoría sin datos inventados | v1.0 |
| AC-008 | Comparadores | Comparar instrumentos compatibles | v1.0 |
| AC-009 | Brokers | Consultar información y condiciones | v1.2 |
| AC-010 | Calculadoras | Obtener resultados deterministas verificables | v1.0 / v1.1 |
| AC-011 | Portafolio virtual | Registrar operaciones simuladas | v1.1 |
| AC-012 | Portafolio personal | Registrar operaciones declaradas | v1.1 |
| AC-013 | Privacidad | Impedir acceso a datos ajenos en backend | v0.1 / v1.1 |
| AC-014 | Finanzas personales | Registrar ingresos, gastos y transferencias | v1.1 |
| AC-015 | Economía | Consultar indicadores con procedencia | v1.2 |
| AC-016 | Noticias | Mostrar fuente original y enlace | v1.2 |
| AC-017 | Calendario | Mostrar eventos en zona horaria correcta | v1.2 |
| AC-018 | Academia | Consultar contenidos y progreso | v1.2 |
| AC-019 | IA | Consultar datos vía herramientas sin alucinar | v2.0 |
| AC-020 | Alertas | Configurar condiciones y recibir notificaciones | v1.1 |
| AC-021 | Responsive | Uso fluido en móvil, tablet y escritorio | v0.1 / v1.0 |
| AC-022 | Auditoría | Registrar operaciones sensibles en `AuditLog` | v0.1 |
| AC-023 | Data Engine | Gestionar fallos de proveedores (`STALE`/circuit breaker) | v1.0 |
| AC-024 | Suscripciones | Aplicar límites dinámicos desde backend | v2.0 |
