---
name: testing-financial-qa
description: Estándares de pruebas para FivalHub: cálculo financiero determinista con Decimal, pruebas de permisos y propiedad (IDOR), mocks de proveedores, Vitest y Playwright E2E.
---

# Testing & Financial QA — FivalHub

## 1. Pruebas Financieras Deterministas (Pytest)
Todo módulo de `calculators/` y `portfolios/` debe tener suite de pruebas con:
- **Casos de referencia conocidos** (ej. interés compuesto verificado contra fórmula matemática estándar).
- **Casos límite:** Tasas `0%`, plazos `0` o `1`, cantidades fraccionarias de cripto (`0.00000001`), comisiones mayores al monto, venta total vs. venta parcial, intento de vender más de la posición disponible (debe fallar).
- **Multimoneda:** Reconciliación de portafolio cuando el activo cotiza en `EUR` y la moneda base del portafolio es `USD` usando `FXRate`.
- **Reconstrucción:** Verificar que recalcular `PortfolioAsset` desde cero a partir de `PortfolioTransaction` produce exactamente el mismo resultado que la proyección incremental.

## 2. Pruebas de Seguridad y Permisos (Obligatorio en cada PR)
- **Anti-IDOR:** Todo endpoint privado (`portfolios`, `personal_finance`, `alerts`, `intelligence`) debe tener un test donde el `Usuario B` intenta `GET`, `PATCH` y `DELETE` sobre un recurso del `Usuario A` y recibe `403` o `404`.
- **Límites de Plan:** Probar que un usuario `FREE` que intenta crear el portafolio #3 o la alerta #4 recibe `403` con código `PLAN_LIMIT_REACHED`.

## 3. Mocks, Frontend y E2E
- **Proveedores externos:** En `Pytest`, **prohibido** hacer llamadas reales de red a Finnhub, CoinGecko, FRED o LLMs. Usar fixtures JSON reales mockeados con `respx` o `responses`.
- **Frontend (Vitest):** Probar formateadores de moneda/decimales (`es` vs `en`), validaciones Zod y estados `Loading`/`Empty`/`Error`/`N/D`.
- **E2E (Playwright):** Flujos críticos: Registro + Login -> Búsqueda global -> Cambiar Esencial/Pro -> Crear portafolio virtual y registrar compra -> Cambiar idioma ES/EN y Light/Dark.
