---
name: backend-django-drf
description: Mejores prácticas para fivalhub-backend con Python, Django, DRF, Celery y PostgreSQL/TimescaleDB. Activar al escribir modelos, serializers, vistas, servicios, selectores o tareas asíncronas.
---

# Backend Django + DRF — FivalHub

## 1. Arquitectura Interna por App
Mantener separación estricta de responsabilidades:
- `models.py`: Definición de esquema, constraints de integridad (`UniqueConstraint`, `CheckConstraint`), índices y UUIDs como PK.
- `services.py`: Toda la lógica de negocio y mutaciones. Usar `@transaction.atomic` en operaciones financieras (portafolios, transacciones personales, alertas).
- `selectors.py`: Consultas de lectura complejas y optimizadas (`select_related`, `prefetch_related`, anotaciones SQL).
- `views.py`: Delgado. Solo deserializa, verifica permisos DRF y llama a un `service` o `selector`.
- `serializers.py`: Validación de estructura y formato. Serializar `Decimal` como string para preservar precisión en JSON.

## 2. Reglas de Dominio Financiero
- **Cero `float`:** Usar `decimal.Decimal` en Python y `DecimalField` en Django para dinero, cantidades, tasas y porcentajes. Redondear solo al final usando `ROUND_HALF_UP` o la convención explícita de la calculadora.
- **Fechas UTC:** Usar siempre `django.utils.timezone.now()` y almacenar en UTC.
- **Portafolios:** `PortfolioTransaction` es la fuente de verdad. Al registrar `BUY`/`SELL`, validar saldo/posición dentro de `transaction.atomic()` usando `select_for_update()` sobre el portafolio para evitar condiciones de carrera.

## 3. Seguridad, Permisos y OpenAPI
- **Validación de propietario:** Toda vista sobre recursos privados debe usar un permiso personalizado (`IsOwner`) y filtrar el `queryset` por `owner=request.user`.
- **Límites de suscripción:** Validar capacidades (`max_portfolios`, `ai_queries_per_day`) en `services.py` consultando `subscriptions`, nunca confiar en el frontend.
- **OpenAPI:** Decorar vistas complejas con `@extend_schema` de `drf-spectacular` para que el frontend genere tipos TypeScript exactos.
- **Celery:** Todas las tareas deben ser **idempotentes**, tener `soft_time_limit` y `time_limit`, política de reintentos exponencial y registrar su resultado en `DataIngestionJob` cuando aplique.
