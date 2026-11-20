---
name: frontend-nextjs-ts
description: Mejores prácticas para fivalhub-frontend con Next.js (App Router), TypeScript estricto, Zod, Apache ECharts, i18n y consumo seguro de la API de Django mediante cookies HttpOnly.
---

# Frontend Next.js + TypeScript — FivalHub

## 1. Server vs. Client Components
- **Server Components (RSC) por defecto** para páginas públicas (`/markets`, `/instruments/[slug]`, `/economy`, `/news`, `/academy`) para garantizar SSR rápido y SEO/GEO óptimo.
- **`'use client'` únicamente** en hojas interactivas del árbol: gráficos Apache ECharts, tablas con filtros locales, formularios (`react-hook-form` + `zod`), modales de búsqueda (`Cmd+K`) y toggles de tema/densidad.

## 2. Comunicación con Backend y Tipado
- **Cero llamadas directas a APIs externas financieras o de IA.** Todo pasa por `src/services/` hacia `/api/v1/` del backend Django.
- **Contratos OpenAPI:** Usar los tipos generados en `src/types/api.d.ts` (`openapi-typescript`). Prohibido usar `any` o redefinir interfaces de API manualmente.
- **Autenticación por Cookies `HttpOnly`:** Todas las peticiones `fetch` usan `credentials: 'include'` y envían la cabecera `X-CSRFToken` en mutaciones. Nunca guardar JWTs en `localStorage` ni `sessionStorage`.

## 3. Formato Numérico, Moneda e i18n
- **Cero texto quemado:** Todo label visible en UI proviene de diccionarios `i18n` (`es` y `en`).
- **Precisión visual:** Los montos llegan del backend como `string` decimal. Formatearlos para visualización usando `Intl.NumberFormat` respetando el locale y la moneda (`ISO 4217`) del usuario, sin convertirlos a `Number` si se van a reenviar al backend.
- **Apache ECharts:** Encapsular en un componente base reutilizable que escuche cambios de tema (`Light`/`Dark`) y tamaño (`ResizeObserver`), liberando la instancia (`chart.dispose()`) al desmontar.
