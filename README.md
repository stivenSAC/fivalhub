# FivalHub

Centro financiero web integral, bilingüe (ES/EN) y determinista.

## Estructura del Workspace

```text
fivalhub/
├── context.md              # Visión, reglas no negociables y fases
├── design.md               # Sistema de diseño y UI/UX
├── specifications/         # Especificaciones técnicas modulares
├── .agents/skills/         # Reglas y estándares para desarrollo y agentes
├── nginx/                  # Configuración de proxy inverso
├── docker-compose.yml      # Orquestación local (DB, Redis, Backend, Celery, Frontend, Nginx)
├── fivalhub-backend/       # Monolito modular Python + Django + DRF + Celery
└── fivalhub-frontend/      # Next.js (App Router) + TypeScript + Tailwind + ECharts
```

## Arranque Rápido (Docker Compose)

1. Copia las variables de entorno en la raíz:
   ```bash
   cp .env.example .env
   ```
2. Levanta todos los servicios:
   ```bash
   docker compose up --build
   ```
3. Accesos locales:
   - **Frontend (vía Nginx):** http://localhost
   - **API Healthcheck:** http://localhost/api/v1/health/
   - **Documentación OpenAPI (Swagger):** http://localhost/api/v1/docs/
   - **Django Admin:** http://localhost/admin/

## Comandos Útiles

- **Ejecutar tests del backend:**
  ```bash
  docker compose exec backend pytest
  ```
- **Generar tipos TypeScript desde OpenAPI:**
  ```bash
  docker compose exec frontend pnpm generate:api-types
  ```
