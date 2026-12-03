from celery import shared_task

from apps.data_engine.services import single_flight_lock
from apps.economic_data.models import EconomicIndicator
from apps.economic_data.services import ingest_economic_indicator
from integrations.economic_providers.fred import FREDProvider
from integrations.economic_providers.worldbank import WorldBankProvider
from integrations.market_providers.base import ProviderUnavailableError

ECONOMIC_ADAPTERS = {
    "fred": FREDProvider,
    "world_bank": WorldBankProvider,
}


@shared_task(
    bind=True,
    soft_time_limit=60,
    time_limit=120,
    autoretry_for=(ProviderUnavailableError,),
    retry_backoff=True,
    max_retries=3,
)
def sync_economic_indicator_task(self, indicator_id: str, limit: int = 120) -> int:
    indicator = (
        EconomicIndicator.objects.filter(id=indicator_id, is_active=True)
        .select_related("source")
        .first()
    )
    if indicator is None:
        return 0
    adapter_cls = ECONOMIC_ADAPTERS.get(indicator.source.code)
    if adapter_cls is None:
        return 0

    with single_flight_lock(f"econ:{indicator.id}", timeout=60) as acquired:
        if not acquired:
            return 0
        return ingest_economic_indicator(
            indicator=indicator,
            adapter=adapter_cls(),
            limit=limit,
        )
