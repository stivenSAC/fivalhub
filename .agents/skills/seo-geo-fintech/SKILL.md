---
name: seo-geo-fintech
description: Estándares de SEO técnico y GEO (Generative Engine Optimization) para FivalHub en español e inglés. Activar al crear rutas públicas, fichas de instrumentos, calculadoras, noticias o páginas de academia.
---

# SEO & GEO Fintech — FivalHub

## 1. Arquitectura de URLs Bilingüe (SEO Internacional)
- Todas las rutas públicas usan prefijo de idioma explícito: `/es/...` y `/en/...`.
- Configurar etiquetas `<link rel="alternate" hreflang="es" ... />`, `hreflang="en"` y `hreflang="x-default"` en todas las páginas públicas.
- Usar **slugs semánticos** en fichas de instrumentos y calculadoras (ej. `/es/instrumentos/apple-inc-aapl`, `/en/instruments/apple-inc-aapl`), nunca UUIDs crudos en URLs públicas.

## 2. GEO (Generative Engine Optimization — Citabilidad en Motores IA)
Para que buscadores generativos (Google AI Overviews, Perplexity, ChatGPT Search) citen a FivalHub como fuente confiable:
- **Bloques de respuesta directa (Answer-First):** En fichas de instrumentos, indicadores macro y glosario, incluir al inicio un resumen factual estructurado con cifras exactas, moneda, fecha y fuente.
- **Tablas HTML semánticas reales (`<table>`, `<thead>`, `<th>`):** Los LLMs extraen mejor datos tabulares limpios que `<div>` simulando tablas.
- **Atribución y frescura visible:** Mostrar siempre `Actualizado: YYYY-MM-DD HH:MM UTC | Fuente: ...` en el HTML renderizado en servidor (SSR).
- **Secciones FAQ estructuradas** en calculadoras y academia con preguntas reales que hacen los usuarios en ES y EN.

## 3. Datos Estructurados (JSON-LD) y Rendimiento
- Inyectar Schema.org en SSR según el tipo de página:
  - `FinancialProduct` / `Dataset` en fichas de instrumentos e indicadores macro.
  - `SoftwareApplication` / `HowTo` / `FAQPage` en calculadoras.
  - `NewsArticle` (con `isBasedOn` / fuente original) en noticias.
  - `Course` / `DefinedTerm` en Academia y Glosario.
- Generar `sitemap.xml` dinámico paginado para instrumentos activos y `robots.txt` bloqueando rutas privadas (`/dashboard`, `/portfolios`, `/personal-finance`, `/settings`).
- **Core Web Vitals:** Todo contenido público crítico debe renderizarse en SSR/ISR (no detrás de spinners client-side) para garantizar indexación inmediata y LCP `< 2.5s`.
