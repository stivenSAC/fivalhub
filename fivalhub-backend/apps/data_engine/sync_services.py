import logging
import time
from datetime import UTC, datetime
from decimal import Decimal

from django.core.cache import cache
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.data_engine.catalog_data import (
    EXCHANGES_SPEC,
    FEATURED_CRYPTO_RANKS,
    GLOBAL_CATALOG,
    GLOBAL_FX_QUOTES,
    MARKETS_SPEC,
    PRIORITY_SLUGS,
)
from apps.data_engine.models import DataIngestionJob, DataProvider
from apps.data_engine.services import (
    QUOTE_CACHE_TTL_SECONDS,
    ensure_default_providers,
    ingest_fx_rates,
    is_circuit_open,
    quote_cache_key,
    record_provider_failure,
    reset_circuit,
    serialize_quote_for_cache,
    single_flight_lock,
    validate_quote,
)
from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import HistoricalPrice, Quote
from apps.markets.models import Exchange, Market
from integrations.market_providers.base import (
    NormalizedQuote,
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)
from integrations.market_providers.coingecko import CoinGeckoProvider
from integrations.market_providers.frankfurter import FrankfurterFXProvider
from integrations.market_providers.open_er_api import OpenERAPIProvider
from integrations.market_providers.yahoo_finance import YahooFinanceProvider

logger = logging.getLogger(__name__)


def ensure_extended_providers() -> dict[str, DataProvider]:
    """Ensure both default and extended $0 free-tier data providers exist."""
    ensure_default_providers()
    extended = [
        {
            "code": "yahoo_finance",
            "name": "Yahoo Finance",
            "category": DataProvider.Category.MARKET,
            "base_url": "https://query1.finance.yahoo.com",
            "attribution_required": True,
            "attribution_text": "Market quotes & OHLCV via Yahoo Finance",
            "rate_limit_config": {"delay_seconds": 0.2},
        },
        {
            "code": "open_er_api",
            "name": "ExchangeRate-API (Open)",
            "category": DataProvider.Category.FX,
            "base_url": "https://open.er-api.com/v6",
            "attribution_required": True,
            "attribution_text": "Global FX rates by ExchangeRate-API Open",
            "rate_limit_config": {"requests_per_day": 1500},
        },
        {
            "code": "world_bank",
            "name": "World Bank Open Data",
            "category": DataProvider.Category.ECONOMIC,
            "base_url": "https://api.worldbank.org/v2",
            "attribution_required": True,
            "attribution_text": "Official macroeconomic data by World Bank Open Data",
            "rate_limit_config": {},
        },
        {
            "code": "fred",
            "name": "FRED (Federal Reserve Bank of St. Louis)",
            "category": DataProvider.Category.ECONOMIC,
            "base_url": "https://api.stlouisfed.org/fred",
            "attribution_required": True,
            "attribution_text": "Economic data by FRED, Federal Reserve Bank of St. Louis",
            "rate_limit_config": {"requests_per_minute": 120},
        },
        {
            "code": "fivalhub_calendar",
            "name": "FivalHub Global Calendar",
            "category": DataProvider.Category.ECONOMIC,
            "base_url": "https://fivalhub.io",
            "attribution_required": True,
            "attribution_text": "Scheduled releases compiled by FivalHub (Fed, ECB, BanRep, BLS)",
            "rate_limit_config": {},
        },
    ]
    for spec in extended:
        code = spec["code"]
        defaults = {k: v for k, v in spec.items() if k != "code"}
        DataProvider.objects.get_or_create(code=code, defaults=defaults)
    return {p.code: p for p in DataProvider.objects.all()}


def ensure_markets_and_exchanges() -> tuple[dict[str, Market], dict[str, Exchange]]:
    markets: dict[str, Market] = {}
    for code, name, country, tz, currency in MARKETS_SPEC:
        mkt, _ = Market.objects.get_or_create(
            code=code,
            defaults={
                "name": name,
                "country_code": country,
                "timezone": tz,
                "currency": currency,
            },
        )
        markets[code] = mkt

    exchanges: dict[str, Exchange] = {}
    for mic, market_code, name, tz, website in EXCHANGES_SPEC:
        ex, _ = Exchange.objects.get_or_create(
            mic_code=mic,
            defaults={
                "market": markets[market_code],
                "name": name,
                "timezone": tz,
                "website": website,
            },
        )
        exchanges[mic] = ex
    return markets, exchanges


def _make_unique_slug(base_slug: str, existing_slugs: set[str]) -> str:
    candidate = base_slug[:210] or "asset"
    if candidate not in existing_slugs:
        existing_slugs.add(candidate)
        return candidate
    suffix = 2
    while f"{candidate}-{suffix}" in existing_slugs:
        suffix += 1
    final_slug = f"{candidate}-{suffix}"
    existing_slugs.add(final_slug)
    return final_slug


def sync_top_cryptos(
    *,
    per_page: int = 250,
    page: int = 1,
    adapter: CoinGeckoProvider | None = None,
) -> dict[str, int]:
    """Fetch Top N cryptocurrencies from CoinGecko in a single batch HTTP request."""
    providers = ensure_extended_providers()
    ensure_markets_and_exchanges()
    cg_provider = providers["coingecko"]

    if is_circuit_open(cg_provider.code):
        return {"processed": 0, "created": 0, "skipped_circuit": 1}

    job = DataIngestionJob.objects.create(
        provider=cg_provider,
        job_type="CRYPTO_TOP_BATCH",
        status=DataIngestionJob.Status.RUNNING,
        started_at=timezone.now(),
    )

    cg_adapter = adapter or CoinGeckoProvider()
    try:
        items = cg_adapter.fetch_top_markets(per_page=per_page, page=page)
    except ProviderRateLimitError as exc:
        record_provider_failure(cg_provider.code, force_open=True)
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = str(exc)
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return {"processed": 0, "created": 0, "failed": 1}
    except (ProviderUnavailableError, ProviderError) as exc:
        record_provider_failure(cg_provider.code, force_open=False)
        job.status = DataIngestionJob.Status.FAILED
        job.error_summary = str(exc)
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_summary", "finished_at"])
        return {"processed": 0, "created": 0, "failed": 1}

    reset_circuit(cg_provider.code)

    # Pre-index existing crypto instruments by CoinGecko ID and slug
    by_cg_id: dict[str, Instrument] = {
        ident.identifier_value.lower(): ident.instrument
        for ident in InstrumentIdentifier.objects.filter(
            identifier_type=InstrumentIdentifier.IdentifierType.COINGECKO_ID
        ).select_related("instrument")
    }
    by_slug: dict[str, Instrument] = {
        inst.slug: inst for inst in Instrument.objects.all()
    }
    existing_slugs = set(by_slug.keys())

    created_count = 0
    processed_count = 0
    now_utc = timezone.now()

    with transaction.atomic():
        for item in items:
            inst = by_cg_id.get(item.coin_id)
            if inst is None:
                # Try matching existing crypto by exact slug (e.g., bitcoin, ethereum, solana)
                candidate_slug = slugify(item.coin_id) or slugify(item.name) or slugify(item.symbol)
                matched = by_slug.get(candidate_slug)
                if matched is not None and matched.instrument_type == Instrument.InstrumentType.CRYPTO:
                    inst = matched
                else:
                    base_slug = candidate_slug if candidate_slug not in existing_slugs else f"{candidate_slug}-crypto"
                    unique_slug = _make_unique_slug(base_slug, existing_slugs)
                    meta = {
                        "coingecko_id": item.coin_id,
                        "market_cap_rank": item.market_cap_rank,
                    }
                    if item.market_cap is not None:
                        meta["market_cap_usd"] = str(item.market_cap)
                    if item.coin_id in FEATURED_CRYPTO_RANKS:
                        meta["featured_rank"] = FEATURED_CRYPTO_RANKS[item.coin_id]
                    inst = Instrument.objects.create(
                        instrument_type=Instrument.InstrumentType.CRYPTO,
                        name=item.name,
                        slug=unique_slug,
                        country_code="",
                        currency="USD",
                        description=f"{item.name} ({item.symbol}/USD) digital asset tracked via CoinGecko.",
                        metadata=meta,
                    )
                    by_slug[inst.slug] = inst
                    created_count += 1
            else:
                meta = dict(inst.metadata or {})
                meta["coingecko_id"] = item.coin_id
                if item.market_cap_rank is not None:
                    meta["market_cap_rank"] = item.market_cap_rank
                if item.market_cap is not None:
                    meta["market_cap_usd"] = str(item.market_cap)
                if item.coin_id in FEATURED_CRYPTO_RANKS:
                    meta["featured_rank"] = FEATURED_CRYPTO_RANKS[item.coin_id]
                inst.metadata = meta
                inst.save(update_fields=["metadata", "updated_at"])

            by_cg_id[item.coin_id] = inst

            InstrumentIdentifier.objects.get_or_create(
                instrument=inst,
                identifier_type=InstrumentIdentifier.IdentifierType.COINGECKO_ID,
                identifier_value=item.coin_id,
                exchange=None,
                provider=cg_provider,
            )
            # Ensure primary ticker identifier exists (avoid colliding on duplicate ticker across coins)
            if not InstrumentIdentifier.objects.filter(
                instrument=inst,
                identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
            ).exists():
                if not InstrumentIdentifier.objects.filter(
                    identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
                    identifier_value=item.symbol,
                    exchange=None,
                    provider=cg_provider,
                ).exists():
                    InstrumentIdentifier.objects.create(
                        instrument=inst,
                        identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
                        identifier_value=item.symbol,
                        exchange=None,
                        provider=cg_provider,
                    )
                else:
                    InstrumentIdentifier.objects.get_or_create(
                        instrument=inst,
                        identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
                        identifier_value=item.symbol,
                        exchange=None,
                        provider=None,
                    )

            market_ts = item.market_timestamp or now_utc
            normalized = NormalizedQuote(
                price=item.price,
                currency="USD",
                change=item.change_24h,
                change_percent=item.change_percent_24h,
                volume=item.volume_24h,
                market_timestamp=market_ts,
                data_status=Quote.DataStatus.DELAYED,
            )
            validation_status = validate_quote(normalized)
            quote = Quote.objects.create(
                instrument=inst,
                provider=cg_provider,
                price=item.price,
                currency="USD",
                change=item.change_24h,
                change_percent=item.change_percent_24h,
                volume=item.volume_24h,
                market_timestamp=market_ts,
                received_timestamp=now_utc,
                data_status=Quote.DataStatus.DELAYED,
                validation_status=validation_status,
            )
            if validation_status == Quote.ValidationStatus.VALID:
                cache.set(
                    quote_cache_key(inst.id),
                    serialize_quote_for_cache(quote),
                    timeout=QUOTE_CACHE_TTL_SECONDS,
                )
            processed_count += 1

    job.status = DataIngestionJob.Status.SUCCESS
    job.records_processed = processed_count
    job.finished_at = timezone.now()
    job.save(update_fields=["status", "records_processed", "finished_at"])
    return {"processed": processed_count, "created": created_count}


def upsert_curated_catalog_instruments() -> list[tuple[Instrument, str]]:
    """Idempotently create/update all ~220 global non-crypto catalog instruments."""
    providers = ensure_extended_providers()
    _, exchanges = ensure_markets_and_exchanges()
    yahoo_provider = providers["yahoo_finance"]

    pairs: list[tuple[Instrument, str]] = []
    with transaction.atomic():
        for (
            slug,
            name,
            ticker,
            yahoo_symbol,
            inst_type,
            country,
            currency,
            ex_mic,
            desc,
            featured_rank,
        ) in GLOBAL_CATALOG:
            inst, _ = Instrument.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "instrument_type": inst_type,
                    "country_code": country,
                    "currency": currency,
                    "description": desc,
                    "metadata": {},
                },
            )
            meta = dict(inst.metadata or {})
            meta["yahoo_symbol"] = yahoo_symbol
            if featured_rank is not None:
                meta["featured_rank"] = featured_rank
            if inst.metadata != meta:
                inst.metadata = meta
                inst.save(update_fields=["metadata", "updated_at"])

            exchange_obj = exchanges.get(ex_mic) if ex_mic else None

            if not InstrumentIdentifier.objects.filter(
                instrument=inst,
                identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
                identifier_value=ticker,
            ).exists():
                InstrumentIdentifier.objects.get_or_create(
                    instrument=inst,
                    identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
                    identifier_value=ticker,
                    exchange=exchange_obj,
                    provider=yahoo_provider,
                )

            InstrumentIdentifier.objects.get_or_create(
                instrument=inst,
                identifier_type=InstrumentIdentifier.IdentifierType.PROVIDER_SYMBOL,
                identifier_value=yahoo_symbol,
                exchange=exchange_obj,
                provider=yahoo_provider,
            )
            pairs.append((inst, yahoo_symbol))
    return pairs


def sync_yahoo_instruments(
    *,
    only_priority: bool = False,
    include_history: bool = True,
    delay_seconds: float = 0.15,
    max_symbols: int | None = None,
    adapter: YahooFinanceProvider | None = None,
) -> dict[str, int]:
    """Sync live quotes (and optionally 1Y daily OHLCV history) for curated instruments via Yahoo Finance."""
    providers = ensure_extended_providers()
    yahoo_provider = providers["yahoo_finance"]
    pairs = upsert_curated_catalog_instruments()

    if only_priority:
        pairs = [(inst, sym) for inst, sym in pairs if inst.slug in PRIORITY_SLUGS]
    if max_symbols is not None:
        pairs = pairs[:max_symbols]

    if is_circuit_open(yahoo_provider.code):
        return {"quotes_synced": 0, "candles_synced": 0, "failed": 0, "skipped_circuit": 1}

    job = DataIngestionJob.objects.create(
        provider=yahoo_provider,
        job_type="YAHOO_PRIORITY_SYNC" if only_priority else "YAHOO_FULL_CATALOG_SYNC",
        status=DataIngestionJob.Status.RUNNING,
        started_at=timezone.now(),
    )

    yh_adapter = adapter or YahooFinanceProvider()
    quotes_synced = 0
    candles_synced = 0
    failed = 0
    now_utc = timezone.now()

    for idx, (inst, symbol) in enumerate(pairs):
        if is_circuit_open(yahoo_provider.code):
            break
        try:
            range_ov = "1y" if include_history else "5d"
            limit = 365 if include_history else 5
            norm_quote, candles = yh_adapter.fetch_quote_and_history(
                symbol,
                interval="1d",
                range_override=range_ov,
                limit=limit,
            )
        except ProviderRateLimitError as exc:
            logger.warning("Yahoo rate limit hit on %s: %s", symbol, exc)
            record_provider_failure(yahoo_provider.code, force_open=True)
            failed += 1
            break
        except (ProviderUnavailableError, ProviderError) as exc:
            logger.warning("Yahoo fetch failed for %s (%s): %s", inst.slug, symbol, exc)
            failed += 1
            continue

        reset_circuit(yahoo_provider.code)
        validation_status = validate_quote(norm_quote)
        quote = Quote.objects.create(
            instrument=inst,
            provider=yahoo_provider,
            price=norm_quote.price,
            currency=inst.currency or norm_quote.currency,
            change=norm_quote.change,
            change_percent=norm_quote.change_percent,
            volume=norm_quote.volume,
            market_timestamp=norm_quote.market_timestamp,
            received_timestamp=now_utc,
            data_status=norm_quote.data_status,
            validation_status=validation_status,
        )
        if validation_status == Quote.ValidationStatus.VALID:
            cache.set(
                quote_cache_key(inst.id),
                serialize_quote_for_cache(quote),
                timeout=QUOTE_CACHE_TTL_SECONDS,
            )
            quotes_synced += 1

        if include_history and candles:
            rows = [
                HistoricalPrice(
                    instrument=inst,
                    provider=yahoo_provider,
                    interval=HistoricalPrice.Interval.D1,
                    timestamp=c.timestamp,
                    open=c.open,
                    high=c.high,
                    low=c.low,
                    close=c.close,
                    adjusted_close=c.adjusted_close,
                    volume=c.volume,
                )
                for c in candles
                if c.close > Decimal("0") and c.low <= c.high
            ]
            if rows:
                HistoricalPrice.objects.bulk_create(rows, ignore_conflicts=True)
                candles_synced += len(rows)

        if delay_seconds > 0 and idx < len(pairs) - 1:
            time.sleep(delay_seconds)

    job.records_processed = quotes_synced
    job.records_failed = failed
    job.status = (
        DataIngestionJob.Status.SUCCESS
        if failed == 0
        else (DataIngestionJob.Status.PARTIAL if quotes_synced > 0 else DataIngestionJob.Status.FAILED)
    )
    job.finished_at = timezone.now()
    job.save(update_fields=["status", "records_processed", "records_failed", "finished_at"])

    return {
        "quotes_synced": quotes_synced,
        "candles_synced": candles_synced,
        "failed": failed,
    }


def sync_global_fx_rates(
    *,
    frankfurter_adapter: FrankfurterFXProvider | None = None,
    open_er_adapter: OpenERAPIProvider | None = None,
) -> dict[str, int]:
    """Sync global + LATAM FX rates from Frankfurter (ECB) and Open ER-API."""
    providers = ensure_extended_providers()
    ecb_processed = ingest_fx_rates(
        provider=providers["frankfurter"],
        adapter=frankfurter_adapter or FrankfurterFXProvider(),
        base_currency="USD",
        quote_currencies=GLOBAL_FX_QUOTES,
    )
    er_processed = ingest_fx_rates(
        provider=providers["open_er_api"],
        adapter=open_er_adapter or OpenERAPIProvider(),
        base_currency="USD",
        quote_currencies=GLOBAL_FX_QUOTES,
    )
    return {"frankfurter": ecb_processed, "open_er_api": er_processed}


def discover_and_ingest_symbol(
    query: str,
    *,
    adapter: YahooFinanceProvider | None = None,
) -> Instrument | None:
    """On-demand symbol discovery with Redis single-flight lock for user searches."""
    clean = (query or "").strip()
    if len(clean) < 1 or len(clean) > 24:
        return None
    providers = ensure_extended_providers()
    yahoo_provider = providers["yahoo_finance"]
    if is_circuit_open(yahoo_provider.code):
        return None

    lock_key = f"discover:{clean.lower()}"
    with single_flight_lock(lock_key, timeout=20) as acquired:
        if not acquired:
            return None
        yh = adapter or YahooFinanceProvider()
        try:
            candidates = yh.search_symbols(clean, limit=3)
        except (ProviderRateLimitError, ProviderUnavailableError, ProviderError):
            return None
        if not candidates:
            return None

        best = candidates[0]
        type_map = {
            "EQUITY": Instrument.InstrumentType.STOCK,
            "ETF": Instrument.InstrumentType.ETF,
            "INDEX": Instrument.InstrumentType.INDEX,
            "CRYPTOCURRENCY": Instrument.InstrumentType.CRYPTO,
            "FUTURE": Instrument.InstrumentType.COMMODITY,
            "CURRENCY": Instrument.InstrumentType.FOREX,
            "MUTUALFUND": Instrument.InstrumentType.FUND,
        }
        inst_type = type_map.get(best.quote_type, Instrument.InstrumentType.STOCK)

        existing = InstrumentIdentifier.objects.filter(
            identifier_type=InstrumentIdentifier.IdentifierType.PROVIDER_SYMBOL,
            identifier_value__iexact=best.symbol,
            provider=yahoo_provider,
        ).select_related("instrument").first()
        if existing is not None:
            return existing.instrument

        try:
            norm_quote, candles = yh.fetch_quote_and_history(best.symbol, interval="1d", range_override="1y", limit=365)
        except (ProviderRateLimitError, ProviderUnavailableError, ProviderError):
            return None

        base_slug = slugify(best.name) or slugify(best.symbol)
        existing_slugs = set(Instrument.objects.values_list("slug", flat=True))
        unique_slug = _make_unique_slug(base_slug, existing_slugs)

        with transaction.atomic():
            inst = Instrument.objects.create(
                instrument_type=inst_type,
                name=best.name,
                slug=unique_slug,
                country_code="US" if norm_quote.currency == "USD" else "",
                currency=norm_quote.currency,
                description=f"{best.name} ({best.symbol}) discovered on-demand via Yahoo Finance.",
                metadata={"yahoo_symbol": best.symbol, "discovered_on_demand": True},
            )
            InstrumentIdentifier.objects.get_or_create(
                instrument=inst,
                identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
                identifier_value=best.symbol.upper()[:120],
                exchange=None,
                provider=yahoo_provider,
            )
            InstrumentIdentifier.objects.get_or_create(
                instrument=inst,
                identifier_type=InstrumentIdentifier.IdentifierType.PROVIDER_SYMBOL,
                identifier_value=best.symbol,
                exchange=None,
                provider=yahoo_provider,
            )
            quote = Quote.objects.create(
                instrument=inst,
                provider=yahoo_provider,
                price=norm_quote.price,
                currency=norm_quote.currency,
                change=norm_quote.change,
                change_percent=norm_quote.change_percent,
                volume=norm_quote.volume,
                market_timestamp=norm_quote.market_timestamp,
                received_timestamp=datetime.now(tz=UTC),
                data_status=norm_quote.data_status,
                validation_status=validate_quote(norm_quote),
            )
            cache.set(
                quote_cache_key(inst.id),
                serialize_quote_for_cache(quote),
                timeout=QUOTE_CACHE_TTL_SECONDS,
            )
            if candles:
                HistoricalPrice.objects.bulk_create(
                    [
                        HistoricalPrice(
                            instrument=inst,
                            provider=yahoo_provider,
                            interval=HistoricalPrice.Interval.D1,
                            timestamp=c.timestamp,
                            open=c.open,
                            high=c.high,
                            low=c.low,
                            close=c.close,
                            adjusted_close=c.adjusted_close,
                            volume=c.volume,
                        )
                        for c in candles
                        if c.close > Decimal("0") and c.low <= c.high
                    ],
                    ignore_conflicts=True,
                )
        return inst
