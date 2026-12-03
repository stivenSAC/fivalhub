from decimal import ROUND_HALF_UP, Decimal

from django.core.cache import cache
from django.db import transaction
from django.utils import timezone

from apps.data_engine.models import DataIngestionJob
from apps.data_engine.services import (
    is_circuit_open,
    record_provider_failure,
    reset_circuit,
)
from apps.economic_data.models import EconomicIndicator, EconomicObservation
from integrations.economic_providers.base import BaseEconomicProvider
from integrations.market_providers.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)

OBS_QUANT = Decimal("0.000001")


def _q_obs(value: Decimal) -> Decimal:
    return value.quantize(OBS_QUANT, rounding=ROUND_HALF_UP)


def indicator_history_cache_key(indicator_id) -> str:
    return f"econ:history:{indicator_id}"


def ingest_economic_indicator(
    *,
    indicator: EconomicIndicator,
    adapter: BaseEconomicProvider,
    limit: int = 120,
) -> int:
    """Ingest observations for an EconomicIndicator using a free provider adapter.

    Respects circuit breaker, records DataIngestionJob, and upserts with pure Decimal.
    """
    provider = indicator.source
    if is_circuit_open(provider.code):
        return 0

    job = DataIngestionJob.objects.create(
        provider=provider,
        job_type=f"ECONOMIC:{indicator.code}",
        status=DataIngestionJob.Status.RUNNING,
        started_at=timezone.now(),
    )

    try:
        observations = adapter.fetch_observations(
            series_code=indicator.code,
            country_code=indicator.country_code,
            limit=limit,
        )
    except (ProviderRateLimitError, ProviderUnavailableError, ProviderError) as exc:
        record_provider_failure(provider.code)
        job.status = DataIngestionJob.Status.FAILED
        job.finished_at = timezone.now()
        job.error_summary = str(exc)
        job.save(update_fields=["status", "finished_at", "error_summary"])
        raise

    reset_circuit(provider.code)
    upserted = 0
    with transaction.atomic():
        for obs in observations:
            _, created = EconomicObservation.objects.update_or_create(
                indicator=indicator,
                period_date=obs.period_date,
                source=provider,
                defaults={
                    "value": _q_obs(obs.value),
                    "publication_date": obs.publication_date,
                    "revision_date": obs.revision_date,
                },
            )
            if created or True:
                upserted += 1

    cache.delete(indicator_history_cache_key(indicator.id))
    job.status = DataIngestionJob.Status.SUCCESS
    job.finished_at = timezone.now()
    job.records_processed = upserted
    job.save(update_fields=["status", "finished_at", "records_processed"])
    return upserted
