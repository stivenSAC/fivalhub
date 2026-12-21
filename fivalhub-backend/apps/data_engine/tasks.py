from celery import shared_task

from apps.data_engine.models import DataProvider
from apps.data_engine.platform_sync import (
    sync_all_rss_news,
    sync_world_bank_indicators,
)
from apps.data_engine.services import (
    ingest_fx_rates,
    ingest_history,
    ingest_quote,
    single_flight_lock,
)
from apps.data_engine.sync_services import (
    sync_global_fx_rates,
    sync_top_cryptos,
    sync_yahoo_instruments,
)
from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import HistoricalPrice
from integrations.market_providers.base import ProviderUnavailableError
from integrations.market_providers.coingecko import CoinGeckoProvider
from integrations.market_providers.finnhub import FinnhubProvider
from integrations.market_providers.frankfurter import FrankfurterFXProvider
from integrations.market_providers.twelvedata import TwelveDataProvider
from integrations.market_providers.yahoo_finance import YahooFinanceProvider

MARKET_ADAPTERS = {
    "finnhub": FinnhubProvider,
    "coingecko": CoinGeckoProvider,
    "twelvedata": TwelveDataProvider,
    "yahoo_finance": YahooFinanceProvider,
}


@shared_task(
    bind=True,
    soft_time_limit=60,
    time_limit=120,
    autoretry_for=(ProviderUnavailableError,),
    retry_backoff=True,
    max_retries=3,
)
def sync_fx_rates_task(
    self,
    base_currency: str = "USD",
    quote_currencies: list[str] | None = None,
) -> int:
    targets = quote_currencies or ["EUR", "GBP", "MXN", "CAD", "JPY"]
    provider = DataProvider.objects.filter(
        code="frankfurter",
        status=DataProvider.Status.ACTIVE,
    ).first()
    if provider is None:
        return 0
    with single_flight_lock(f"fx:{base_currency}", timeout=60) as acquired:
        if not acquired:
            return 0
        return ingest_fx_rates(
            provider=provider,
            adapter=FrankfurterFXProvider(),
            base_currency=base_currency,
            quote_currencies=targets,
        )


@shared_task(
    bind=True,
    soft_time_limit=60,
    time_limit=120,
    autoretry_for=(ProviderUnavailableError,),
    retry_backoff=True,
    max_retries=3,
)
def sync_instrument_quote_task(self, instrument_id: str, provider_code: str) -> bool:
    instrument = Instrument.objects.filter(id=instrument_id).first()
    provider = DataProvider.objects.filter(
        code=provider_code,
        status=DataProvider.Status.ACTIVE,
    ).first()
    adapter_cls = MARKET_ADAPTERS.get(provider_code)
    if instrument is None or provider is None or adapter_cls is None:
        return False

    identifier = (
        InstrumentIdentifier.objects.filter(instrument=instrument, provider=provider).first()
        or InstrumentIdentifier.objects.filter(
            instrument=instrument,
            identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
        ).first()
    )
    if identifier is None:
        return False

    with single_flight_lock(f"quote:{instrument.id}:{provider.code}", timeout=30) as acquired:
        if not acquired:
            return False
        quote = ingest_quote(
            instrument=instrument,
            provider=provider,
            adapter=adapter_cls(),
            symbol=identifier.identifier_value,
        )
        return quote is not None


@shared_task(
    bind=True,
    soft_time_limit=90,
    time_limit=180,
    autoretry_for=(ProviderUnavailableError,),
    retry_backoff=True,
    max_retries=3,
)
def sync_instrument_history_task(
    self,
    instrument_id: str,
    provider_code: str,
    interval: str = HistoricalPrice.Interval.D1,
    limit: int = 365,
) -> int:
    instrument = Instrument.objects.filter(id=instrument_id).first()
    provider = DataProvider.objects.filter(
        code=provider_code,
        status=DataProvider.Status.ACTIVE,
    ).first()
    adapter_cls = MARKET_ADAPTERS.get(provider_code)
    if instrument is None or provider is None or adapter_cls is None:
        return 0

    identifier = (
        InstrumentIdentifier.objects.filter(
            instrument=instrument,
            identifier_type=InstrumentIdentifier.IdentifierType.COINGECKO_ID,
        ).first()
        if provider_code == "coingecko"
        else None
    ) or (
        InstrumentIdentifier.objects.filter(instrument=instrument, provider=provider).first()
        or InstrumentIdentifier.objects.filter(
            instrument=instrument,
            identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
        ).first()
    )
    if identifier is None:
        return 0

    with single_flight_lock(
        f"history:{instrument.id}:{provider.code}:{interval}", timeout=90
    ) as acquired:
        if not acquired:
            return 0
        return ingest_history(
            instrument=instrument,
            provider=provider,
            adapter=adapter_cls(),
            symbol=identifier.identifier_value,
            interval=interval,
            limit=limit,
        )


@shared_task(bind=True, soft_time_limit=60, time_limit=120)
def sync_top_cryptos_task(self, per_page: int = 250) -> dict[str, int]:
    with single_flight_lock("batch:coingecko:top", timeout=120) as acquired:
        if not acquired:
            return {"processed": 0, "created": 0, "skipped_lock": 1}
        return sync_top_cryptos(per_page=per_page)


@shared_task(bind=True, soft_time_limit=180, time_limit=240)
def sync_priority_quotes_task(self) -> dict[str, int]:
    with single_flight_lock("batch:yahoo:priority", timeout=240) as acquired:
        if not acquired:
            return {"quotes_synced": 0, "skipped_lock": 1}
        return sync_yahoo_instruments(
            only_priority=True,
            include_history=False,
            delay_seconds=0.15,
        )


@shared_task(bind=True, soft_time_limit=480, time_limit=600)
def sync_full_catalog_daily_task(self) -> dict[str, int]:
    with single_flight_lock("batch:yahoo:full", timeout=600) as acquired:
        if not acquired:
            return {"quotes_synced": 0, "skipped_lock": 1}
        return sync_yahoo_instruments(
            only_priority=False,
            include_history=True,
            delay_seconds=0.2,
        )


@shared_task(bind=True, soft_time_limit=60, time_limit=120)
def sync_global_fx_task(self) -> dict[str, int]:
    with single_flight_lock("batch:fx:global", timeout=90) as acquired:
        if not acquired:
            return {"frankfurter": 0, "open_er_api": 0}
        return sync_global_fx_rates()


@shared_task(bind=True, soft_time_limit=120, time_limit=180)
def sync_all_rss_news_task(self) -> dict[str, int]:
    with single_flight_lock("batch:news:rss", timeout=150) as acquired:
        if not acquired:
            return {"articles_created": 0, "failed_sources": 0}
        return sync_all_rss_news(limit_per_source=20)


@shared_task(bind=True, soft_time_limit=240, time_limit=300)
def sync_world_bank_macro_task(self) -> dict[str, int]:
    with single_flight_lock("batch:macro:worldbank", timeout=300) as acquired:
        if not acquired:
            return {"observations_upserted": 0, "failed_indicators": 0}
        return sync_world_bank_indicators(limit_per_indicator=20)
