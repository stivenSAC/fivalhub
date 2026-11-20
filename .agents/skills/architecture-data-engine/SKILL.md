---
name: architecture-data-engine
description: Reglas de arquitectura del sistema, Data Engine con proveedores 100% gratuitos ($0), caché Redis, TimescaleDB, manejo de frescura/fallos y límites del monolito modular.
---

# Arquitectura & Data Engine — FivalHub

## 1. Principio de Desacoplamiento (Monolito Modular)
- Cada app de Django se comunica con otra mediante sus **`services.py` o `selectors.py` públicos**, evitando importar modelos internos de otro dominio sin necesidad o acoplar transacciones entre módulos no relacionados.
- Los proveedores externos viven aislados en `integrations/<categoria>/<proveedor>.py` implementando una interfaz base abstracta (`BaseMarketProvider`, `BaseFXProvider`, etc.).

## 2. Reglas del Data Engine en Presupuesto \$0
- **Lectura Cache-First:** Toda ruta pública lee `Redis` -> `PostgreSQL/TimescaleDB`. Ningún request HTTP de usuario puede disparar llamadas síncronas sin control a proveedores gratuitos.
- **Single-Flight Lock:** Si un activo nuevo se solicita en frío y no está en caché, usar un lock en Redis (`cache.lock`) para que 100 usuarios concurrentes solo disparen 1 consulta al proveedor.
- **Priorización de Cuotas:**
  - *Alta prioridad:* Activos en watchlists/portafolios activos e índices principales.
  - *Baja prioridad:* Actualización nocturna EOD en batch.
- **Circuit Breaker:** Si un proveedor responde `429` o `5xx` repetidamente, abrir circuito en Redis por `N` minutos, marcar datos expirados como `STALE` y notificar en logs/métricas sin tumbar la UI.

## 3. Series Temporales e Integridad Global
- `HistoricalPrice` y `Quote` usan hypertables de TimescaleDB particionadas por tiempo.
- Nunca identificar un activo global solo por su ticker (`AAPL` existe en múltiples bolsas/monedas). Resolver siempre a través de `InstrumentIdentifier` + `Exchange` (MIC) + `Currency`.
