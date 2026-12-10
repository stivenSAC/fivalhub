from celery import shared_task

from apps.data_engine.models import DataProvider
from apps.data_engine.services import (
    ingest_fx_rates,
    ingest_history,
    ingest_quote,
    single_flight_lock,
)
from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import HistoricalPrice
from integrations.market_providers.base import ProviderUnavailableError
from integrations.market_providers.coingecko import CoinGeckoProvider
from integrations.market_providers.finnhub import FinnhubProvider
from integrations.market_providers.frankfurter import FrankfurterFXProvider
from integrations.market_providers.twelvedata import TwelveDataProvider

MARKET_ADAPTERS = {
    "finnhub": FinnhubProvider,
    "coingecko": CoinGeckoProvider,
    "twelvedata": TwelveDataProvider,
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
