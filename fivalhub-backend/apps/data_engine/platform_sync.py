"""Platform content seeders and live free-tier sync services ($0).

Populates:
- RSS News Sources (EN & ES) + live RSS ingestion
- World Bank Macroeconomic Indicators (12 economies × 5 indicators) + live sync
- Economic Calendar upcoming events
- Curated Global & LATAM Brokers directory
- Bilingual Financial Academy courses, lessons, and glossary
"""

import logging
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from django.db import transaction

from apps.academy.models import Course, GlossaryTerm, Lesson
from apps.brokers.models import Broker
from apps.calendar.models import EconomicEvent
from apps.data_engine.sync_services import ensure_extended_providers
from apps.economic_data.models import EconomicIndicator
from apps.economic_data.services import ingest_economic_indicator
from apps.news.models import NewsArticle, NewsSource
from apps.news.services import ingest_news_source
from integrations.economic_providers.worldbank import WorldBankProvider
from integrations.market_providers.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)
from integrations.news_providers.rss import RSSNewsProvider

logger = logging.getLogger(__name__)

# (code, name, website, feed_url, language, category)
RSS_SOURCES_SPEC = [
    ("investing-en", "Investing.com Markets", "https://www.investing.com", "https://www.investing.com/rss/news.rss", "en", NewsArticle.Category.MARKETS),
    ("marketwatch-en", "MarketWatch Top Stories", "https://www.marketwatch.com", "https://feeds.content.dowjones.io/public/rss/mw_topstories", "en", NewsArticle.Category.MARKETS),
    ("bbc-business-en", "BBC Business", "https://www.bbc.com/news/business", "https://feeds.bbci.co.uk/news/business/rss.xml", "en", NewsArticle.Category.MACRO),
    ("fed-press-en", "Federal Reserve Press Releases", "https://www.federalreserve.gov", "https://www.federalreserve.gov/feeds/press_all.xml", "en", NewsArticle.Category.MACRO),
    ("coindesk-en", "CoinDesk", "https://www.coindesk.com", "https://www.coindesk.com/arc/outboundfeeds/rss/", "en", NewsArticle.Category.CRYPTO),
    ("cointelegraph-en", "Cointelegraph", "https://cointelegraph.com", "https://cointelegraph.com/rss", "en", NewsArticle.Category.CRYPTO),
    ("investing-es", "Investing.com Español", "https://es.investing.com", "https://es.investing.com/rss/news.rss", "es", NewsArticle.Category.MARKETS),
    ("bbc-mundo-es", "BBC Mundo Economía", "https://www.bbc.com/mundo", "https://feeds.bbci.co.uk/mundo/topics/c06gq9v4xp3t/rss.xml", "es", NewsArticle.Category.MACRO),
    ("cointelegraph-es", "Cointelegraph en Español", "https://es.cointelegraph.com", "https://es.cointelegraph.com/rss", "es", NewsArticle.Category.CRYPTO),
]

RSS_METADATA_BY_CODE = {
    code: (lang, cat) for code, _, _, _, lang, cat in RSS_SOURCES_SPEC
}

WORLDBANK_COUNTRIES = ["US", "CO", "MX", "BR", "CL", "AR", "ES", "DE", "GB", "JP", "CN", "CA"]

# (series_code, name, unit, frequency, description)
WORLDBANK_INDICATORS = [
    ("NY.GDP.MKTP.KD.ZG", "GDP Growth (Annual %)", "%", EconomicIndicator.Frequency.ANNUAL, "Annual percentage growth rate of GDP at market prices based on constant local currency (World Bank)."),
    ("FP.CPI.TOTL.ZG", "Inflation, Consumer Prices (Annual %)", "%", EconomicIndicator.Frequency.ANNUAL, "Annual percentage change in the Consumer Price Index (CPI) reflecting cost of goods and services."),
    ("SL.UEM.TOTL.ZS", "Unemployment Rate (% of Labor Force)", "%", EconomicIndicator.Frequency.ANNUAL, "Share of the labor force that is without work but available for and seeking employment (ILO modeled)."),
    ("NY.GDP.MKTP.CD", "Gross Domestic Product (Current USD)", "USD", EconomicIndicator.Frequency.ANNUAL, "Gross domestic product in current U.S. dollars at purchaser's prices."),
    ("FR.INR.RINR", "Real Interest Rate (%)", "%", EconomicIndicator.Frequency.ANNUAL, "Lending interest rate adjusted for inflation as measured by the GDP deflator."),
]


def seed_news_sources() -> list[NewsSource]:
    sources: list[NewsSource] = []
    with transaction.atomic():
        for code, name, website, feed_url, _, _ in RSS_SOURCES_SPEC:
            src, _ = NewsSource.objects.update_or_create(
                code=code,
                defaults={
                    "name": name,
                    "website": website,
                    "feed_url": feed_url,
                    "license_type": "RSS_SUMMARY_ONLY",
                    "attribution_required": True,
                    "status": NewsSource.Status.ACTIVE,
                },
            )
            sources.append(src)
    return sources


def sync_all_rss_news(
    *,
    limit_per_source: int = 20,
    adapter: RSSNewsProvider | None = None,
) -> dict[str, int]:
    seed_news_sources()
    rss_adapter = adapter or RSSNewsProvider()
    created_total = 0
    failed_sources = 0

    for src in NewsSource.objects.filter(status=NewsSource.Status.ACTIVE):
        if not src.feed_url:
            continue
        lang, cat = RSS_METADATA_BY_CODE.get(src.code, ("en", NewsArticle.Category.MARKETS))
        try:
            created_total += ingest_news_source(
                source=src,
                adapter=rss_adapter,
                language=lang,
                category=cat,
                limit=limit_per_source,
            )
        except (ProviderRateLimitError, ProviderUnavailableError, ProviderError) as exc:
            logger.warning("RSS sync failed for %s: %s", src.code, exc)
            failed_sources += 1

    return {"articles_created": created_total, "failed_sources": failed_sources}


def seed_economic_indicators() -> list[EconomicIndicator]:
    providers = ensure_extended_providers()
    wb = providers["world_bank"]
    indicators: list[EconomicIndicator] = []
    with transaction.atomic():
        for country in WORLDBANK_COUNTRIES:
            for code, name, unit, freq, desc in WORLDBANK_INDICATORS:
                ind, _ = EconomicIndicator.objects.get_or_create(
                    code=code,
                    country_code=country,
                    source=wb,
                    defaults={
                        "name": name,
                        "unit": unit,
                        "frequency": freq,
                        "description": desc,
                        "is_active": True,
                    },
                )
                indicators.append(ind)
    return indicators


def sync_world_bank_indicators(
    *,
    limit_per_indicator: int = 25,
    adapter: WorldBankProvider | None = None,
) -> dict[str, int]:
    indicators = seed_economic_indicators()
    wb_adapter = adapter or WorldBankProvider()
    synced = 0
    failed = 0

    for ind in indicators:
        try:
            synced += ingest_economic_indicator(
                indicator=ind,
                adapter=wb_adapter,
                limit=limit_per_indicator,
            )
        except (ProviderRateLimitError, ProviderUnavailableError, ProviderError) as exc:
            logger.warning("World Bank sync failed for %s:%s: %s", ind.country_code, ind.code, exc)
            failed += 1

    return {"observations_upserted": synced, "failed_indicators": failed}


def seed_economic_calendar() -> int:
    providers = ensure_extended_providers()
    cal_provider = providers["fivalhub_calendar"]

    base = datetime.now(tz=UTC).replace(hour=13, minute=30, second=0, microsecond=0)
    # (days_offset, hour_utc, minute_utc, country, title, category, importance, currency, prev, consensus)
    events_spec = [
        (1, 13, 30, "US", "U.S. Initial Jobless Claims", EconomicEvent.Category.MACRO, EconomicEvent.Importance.MEDIUM, "USD", "221K", "224K"),
        (2, 13, 30, "US", "U.S. Core PCE Price Index (MoM)", EconomicEvent.Category.MACRO, EconomicEvent.Importance.HIGH, "USD", "0.2%", "0.2%"),
        (3, 10, 0, "EU", "Eurozone Harmonised CPI (YoY)", EconomicEvent.Category.MACRO, EconomicEvent.Importance.HIGH, "EUR", "2.2%", "2.1%"),
        (4, 18, 0, "CO", "Banco de la República — Decisión de Tasas de Interés", EconomicEvent.Category.CENTRAL_BANK, EconomicEvent.Importance.HIGH, "COP", "9.25%", "9.00%"),
        (5, 19, 0, "MX", "Banxico — Anuncio de Política Monetaria", EconomicEvent.Category.CENTRAL_BANK, EconomicEvent.Importance.HIGH, "MXN", "9.50%", "9.25%"),
        (6, 13, 30, "US", "U.S. Non-Farm Payrolls (NFP) & Unemployment Rate", EconomicEvent.Category.MACRO, EconomicEvent.Importance.HIGH, "USD", "185K", "175K"),
        (8, 12, 45, "EU", "European Central Bank (ECB) Interest Rate Decision", EconomicEvent.Category.CENTRAL_BANK, EconomicEvent.Importance.HIGH, "EUR", "2.75%", "2.50%"),
        (9, 13, 30, "US", "U.S. Consumer Price Index (CPI YoY)", EconomicEvent.Category.MACRO, EconomicEvent.Importance.HIGH, "USD", "2.6%", "2.5%"),
        (10, 19, 0, "US", "Federal Reserve (FOMC) Interest Rate Decision & Press Conference", EconomicEvent.Category.CENTRAL_BANK, EconomicEvent.Importance.HIGH, "USD", "4.25%", "4.00%"),
        (11, 12, 0, "GB", "Bank of England (BoE) Bank Rate Decision", EconomicEvent.Category.CENTRAL_BANK, EconomicEvent.Importance.HIGH, "GBP", "4.50%", "4.25%"),
        (12, 3, 0, "JP", "Bank of Japan (BoJ) Monetary Policy Statement", EconomicEvent.Category.CENTRAL_BANK, EconomicEvent.Importance.HIGH, "JPY", "0.50%", "0.50%"),
        (14, 13, 30, "US", "U.S. Gross Domestic Product (GDP QoQ Advance)", EconomicEvent.Category.MACRO, EconomicEvent.Importance.HIGH, "USD", "2.8%", "2.4%"),
        (15, 14, 0, "CO", "DANE Colombia — Inflación IPC Mensual y Anual", EconomicEvent.Category.MACRO, EconomicEvent.Importance.HIGH, "COP", "5.18%", "5.05%"),
        (16, 21, 30, "BR", "Banco Central do Brasil (COPOM) — Taxa Selic", EconomicEvent.Category.CENTRAL_BANK, EconomicEvent.Importance.HIGH, "BRL", "12.25%", "12.25%"),
        (18, 15, 0, "US", "ISM Manufacturing PMI", EconomicEvent.Category.MACRO, EconomicEvent.Importance.MEDIUM, "USD", "49.3", "49.8"),
        (21, 21, 0, "US", "Big Tech Quarterly Earnings Season Kickoff", EconomicEvent.Category.EARNINGS, EconomicEvent.Importance.HIGH, "USD", "", ""),
    ]

    created = 0
    with transaction.atomic():
        for days_off, hr, mn, country, title, cat, imp, curr, prev, cons in events_spec:
            sched = (base + timedelta(days=days_off)).replace(hour=hr, minute=mn)
            # Idempotent match by country + title so re-running doesn't duplicate events
            existing = EconomicEvent.objects.filter(
                country_code=country,
                title=title,
                source=cal_provider,
            ).first()
            if existing is None:
                EconomicEvent.objects.create(
                    country_code=country,
                    title=title,
                    category=cat,
                    importance=imp,
                    scheduled_at=sched,
                    previous_value=prev,
                    consensus_value=cons,
                    actual_value="",
                    currency=curr,
                    source=cal_provider,
                )
                created += 1
    return created


def seed_brokers() -> int:
    brokers_spec = [
        {
            "slug": "interactive-brokers",
            "name": "Interactive Brokers (IBKR)",
            "website": "https://www.interactivebrokers.com",
            "headquarters_country": "US",
            "supported_countries": ["US", "CO", "MX", "BR", "CL", "AR", "ES", "DE", "GB", "CA", "JP"],
            "regulators": ["SEC", "FINRA", "FCA", "CBI"],
            "supported_assets": ["STOCK", "ETF", "BOND", "FOREX", "COMMODITY", "REIT", "FUND"],
            "base_currencies": ["USD", "EUR", "GBP", "CAD", "JPY", "CHF", "MXN"],
            "min_deposit": Decimal("0.00"),
            "min_deposit_currency": "USD",
            "stock_commission_text": "$0 (IBKR Lite US) / $0.005/share (Pro)",
            "fx_fee_percent": Decimal("0.0020"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": True,
            "has_demo_account": True,
            "description_es": "Bróker institucional y minorista líder mundial con acceso a más de 150 mercados globales, bajas tasas de cambio FX y alta regulación.",
            "description_en": "Leading global institutional and retail broker offering direct access to 150+ exchanges, ultra-low FX conversion spreads, and Tier-1 regulation.",
        },
        {
            "slug": "charles-schwab",
            "name": "Charles Schwab",
            "website": "https://www.schwab.com",
            "headquarters_country": "US",
            "supported_countries": ["US", "CO", "MX", "CL", "ES", "GB"],
            "regulators": ["SEC", "FINRA", "SIPC"],
            "supported_assets": ["STOCK", "ETF", "BOND", "REIT", "FUND"],
            "base_currencies": ["USD"],
            "min_deposit": Decimal("0.00"),
            "min_deposit_currency": "USD",
            "stock_commission_text": "$0 US online equities & ETFs",
            "fx_fee_percent": Decimal("0.0000"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": True,
            "has_demo_account": True,
            "description_es": "Uno de los mayores brókeres estadounidenses (incluye plataforma thinkorswim), ideal para inversión a largo plazo en acciones, ETFs y bonos del Tesoro.",
            "description_en": "Major U.S. brokerage (home of thinkorswim) tailored for long-term stock, ETF, and U.S. Treasury investing with zero online equity commissions.",
        },
        {
            "slug": "trii-colombia",
            "name": "Trii (Acciones & Valores)",
            "website": "https://trii.co",
            "headquarters_country": "CO",
            "supported_countries": ["CO", "PE", "CL"],
            "regulators": ["SFC Colombia", "SMV Perú", "CMF Chile"],
            "supported_assets": ["STOCK", "ETF", "FUND"],
            "base_currencies": ["COP", "PEN", "CLP"],
            "min_deposit": Decimal("50000.00"),
            "min_deposit_currency": "COP",
            "stock_commission_text": "Desde $14.875 COP o 0.25% + IVA",
            "fx_fee_percent": Decimal("0.0000"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": False,
            "has_demo_account": False,
            "description_es": "Aplicación regulada para invertir en la Bolsa de Valores de Colombia (BVC) y el Mercado Global Colombiano (MGC) con ETFs y acciones internacionales en pesos.",
            "description_en": "Regulated Latin American investing app offering direct access to Colombia's BVC stock exchange and Global Market (MGC) ETFs in local currency.",
        },
        {
            "slug": "hapi-trade",
            "name": "Hapi",
            "website": "https://hapi.trade",
            "headquarters_country": "US",
            "supported_countries": ["CO", "MX", "PE", "CL", "AR", "EC", "BR"],
            "regulators": ["SEC", "FINRA", "SIPC"],
            "supported_assets": ["STOCK", "ETF", "CRYPTO", "REIT"],
            "base_currencies": ["USD"],
            "min_deposit": Decimal("5.00"),
            "min_deposit_currency": "USD",
            "stock_commission_text": "$0–$0.15 por orden",
            "fx_fee_percent": Decimal("0.9900"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": True,
            "has_demo_account": False,
            "description_es": "Bróker enfocado en Latinoamérica y regulado en EE. UU. para comprar acciones fraccionadas, ETFs y criptomonedas con fondeo local (PSE y transferencias).",
            "description_en": "LATAM-focused, U.S.-regulated brokerage enabling fractional U.S. stocks, ETFs, and crypto with convenient local Latin American funding rails.",
        },
        {
            "slug": "xtb",
            "name": "XTB",
            "website": "https://www.xtb.com",
            "headquarters_country": "PL",
            "supported_countries": ["ES", "DE", "GB", "CL", "CO", "MX", "PE"],
            "regulators": ["KNF", "FCA", "CNMV", "FSC"],
            "supported_assets": ["STOCK", "ETF", "FOREX", "COMMODITY", "INDEX"],
            "base_currencies": ["USD", "EUR", "GBP"],
            "min_deposit": Decimal("0.00"),
            "min_deposit_currency": "USD",
            "stock_commission_text": "0% hasta €100.000/mes en acciones y ETFs reales",
            "fx_fee_percent": Decimal("0.5000"),
            "inactivity_fee_text": "€10/mes tras 12 meses sin operar",
            "has_fractional_shares": True,
            "has_demo_account": True,
            "description_es": "Bróker europeo cotizado en bolsa con plataforma xStation 5, acciones y ETFs al contado sin comisión hasta 100.000 EUR mensuales y cuenta demo.",
            "description_en": "Publicly listed European broker featuring xStation 5, commission-free real stocks & ETFs up to €100k monthly turnover, and full demo accounts.",
        },
        {
            "slug": "etoro",
            "name": "eToro",
            "website": "https://www.etoro.com",
            "headquarters_country": "GB",
            "supported_countries": ["US", "ES", "DE", "GB", "CO", "MX", "CL", "AU"],
            "regulators": ["FCA", "CySEC", "ASIC", "FINRA"],
            "supported_assets": ["STOCK", "ETF", "CRYPTO", "FOREX", "COMMODITY", "INDEX"],
            "base_currencies": ["USD", "EUR", "GBP"],
            "min_deposit": Decimal("50.00"),
            "min_deposit_currency": "USD",
            "stock_commission_text": "$0–$2 según bolsa",
            "fx_fee_percent": Decimal("0.7500"),
            "inactivity_fee_text": "$10/mes tras 12 meses sin login",
            "has_fractional_shares": True,
            "has_demo_account": True,
            "description_es": "Plataforma multiactivo reconocida por inversión social (CopyTrading), acciones fraccionadas, ETFs y portafolio virtual de $100.000.",
            "description_en": "Multi-asset social investing platform known for CopyTrading, fractional global equities, ETFs, crypto, and a $100,000 virtual demo portfolio.",
        },
        {
            "slug": "trading-212",
            "name": "Trading 212",
            "website": "https://www.trading212.com",
            "headquarters_country": "GB",
            "supported_countries": ["GB", "ES", "DE", "FR", "NL", "IT"],
            "regulators": ["FCA", "CySEC", "BaFin"],
            "supported_assets": ["STOCK", "ETF", "REIT"],
            "base_currencies": ["EUR", "GBP", "USD"],
            "min_deposit": Decimal("1.00"),
            "min_deposit_currency": "EUR",
            "stock_commission_text": "$0 acciones y ETFs",
            "fx_fee_percent": Decimal("0.1500"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": True,
            "has_demo_account": True,
            "description_es": "Bróker europeo popular por sus 'Pies' automatizados de inversión periódica (DCA), acciones fraccionadas desde 1 EUR y comisión FX muy baja.",
            "description_en": "Popular European brokerage offering automated AutoInvest Pies, fractional shares starting at €1, zero stock commissions, and low 0.15% FX fees.",
        },
        {
            "slug": "degiro",
            "name": "DEGIRO",
            "website": "https://www.degiro.eu",
            "headquarters_country": "DE",
            "supported_countries": ["ES", "DE", "FR", "NL", "IT", "PT", "IE"],
            "regulators": ["BaFin", "AFM", "DNB"],
            "supported_assets": ["STOCK", "ETF", "BOND", "REIT", "FUND"],
            "base_currencies": ["EUR"],
            "min_deposit": Decimal("0.01"),
            "min_deposit_currency": "EUR",
            "stock_commission_text": "€1–€3 por operación (ETFs Core €1)",
            "fx_fee_percent": Decimal("0.2500"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": False,
            "has_demo_account": False,
            "description_es": "Bróker europeo supervisado en Alemania (flatexDEGIRO Bank) con amplia selección de ETFs UCITS, bolsas europeas y tarifas competitivas.",
            "description_en": "German-regulated European broker (flatexDEGIRO Bank) favored for UCITS ETFs, broad European exchange connectivity, and transparent pricing.",
        },
        {
            "slug": "gbm-mexico",
            "name": "GBM+",
            "website": "https://gbm.com",
            "headquarters_country": "MX",
            "supported_countries": ["MX"],
            "regulators": ["CNBV México", "CONDUSEF"],
            "supported_assets": ["STOCK", "ETF", "BOND", "FUND"],
            "base_currencies": ["MXN", "USD"],
            "min_deposit": Decimal("100.00"),
            "min_deposit_currency": "MXN",
            "stock_commission_text": "0.25% (BMV/SIC) / Fracciones EE. UU.",
            "fx_fee_percent": Decimal("0.3000"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": True,
            "has_demo_account": False,
            "description_es": "Casa de bolsa digital líder en México con acceso a la BMV, el Sistema Internacional de Cotizaciones (SIC), Trading Global y Smart Cash.",
            "description_en": "Leading Mexican digital brokerage offering access to BMV, SIC international listings, fractional U.S. shares, and daily-yield cash accounts.",
        },
        {
            "slug": "binance",
            "name": "Binance",
            "website": "https://www.binance.com",
            "headquarters_country": "AE",
            "supported_countries": ["CO", "MX", "BR", "AR", "CL", "ES", "FR", "JP"],
            "regulators": ["VARA Dubai", "AMF France", "JFSA"],
            "supported_assets": ["CRYPTO"],
            "base_currencies": ["USD", "EUR", "COP", "MXN", "BRL"],
            "min_deposit": Decimal("10.00"),
            "min_deposit_currency": "USD",
            "stock_commission_text": "0.10% spot maker/taker (cripto)",
            "fx_fee_percent": Decimal("0.1000"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": True,
            "has_demo_account": True,
            "description_es": "Mayor exchange mundial de criptomonedas por volumen, con cientos de pares spot, mercado P2P en monedas latinoamericanas y comisiones spot desde 0.10%.",
            "description_en": "World's largest cryptocurrency exchange by trading volume, supporting hundreds of spot pairs, LATAM P2P rails, and 0.10% spot fees.",
        },
        {
            "slug": "kraken",
            "name": "Kraken",
            "website": "https://www.kraken.com",
            "headquarters_country": "US",
            "supported_countries": ["US", "ES", "DE", "GB", "CA", "AU", "CO", "MX"],
            "regulators": ["FinCEN", "FCA", "CBI", "AUSTRAC"],
            "supported_assets": ["CRYPTO"],
            "base_currencies": ["USD", "EUR", "GBP", "CAD"],
            "min_deposit": Decimal("10.00"),
            "min_deposit_currency": "USD",
            "stock_commission_text": "0.25% maker / 0.40% taker (Kraken Pro)",
            "fx_fee_percent": Decimal("0.2000"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": True,
            "has_demo_account": False,
            "description_es": "Exchange cripto con fuerte enfoque en seguridad, pruebas de reservas auditadas (Proof of Reserves) y libros de órdenes líquidos en USD y EUR.",
            "description_en": "Security-focused cryptocurrency exchange featuring audited Proof of Reserves, deep USD/EUR liquidity, and institutional-grade Kraken Pro execution.",
        },
        {
            "slug": "coinbase",
            "name": "Coinbase",
            "website": "https://www.coinbase.com",
            "headquarters_country": "US",
            "supported_countries": ["US", "ES", "DE", "GB", "CA", "BR", "AU"],
            "regulators": ["SEC (NASDAQ: COIN)", "FinCEN", "NYDFS", "BaFin"],
            "supported_assets": ["CRYPTO"],
            "base_currencies": ["USD", "EUR", "GBP"],
            "min_deposit": Decimal("2.00"),
            "min_deposit_currency": "USD",
            "stock_commission_text": "0.40% maker / 0.60% taker (Advanced)",
            "fx_fee_percent": Decimal("0.5000"),
            "inactivity_fee_text": "None",
            "has_fractional_shares": True,
            "has_demo_account": False,
            "description_es": "Exchange público listado en NASDAQ (COIN), custodio principal de múltiples ETFs spot de Bitcoin en EE. UU. y plataforma intuitiva para principiantes y avanzados.",
            "description_en": "Publicly traded U.S. crypto exchange (NASDAQ: COIN) and primary custodian for major spot Bitcoin ETFs, offering beginner and Advanced order books.",
        },
    ]

    created = 0
    with transaction.atomic():
        for spec in brokers_spec:
            slug = spec["slug"]
            defaults = {k: v for k, v in spec.items() if k != "slug"}
            _, was_created = Broker.objects.update_or_create(slug=slug, defaults=defaults)
            if was_created:
                created += 1
    return created


def seed_academy() -> dict[str, int]:
    courses_spec = [
        {
            "slug": "fundamentos-de-inversion",
            "title_es": "Fundamentos de Inversión y Construcción de Patrimonio",
            "title_en": "Investing Fundamentals & Wealth Building",
            "summary_es": "Aprende cómo funciona el interés compuesto, el perfil de riesgo, la diversificación global y cómo evitar los errores más costosos al empezar.",
            "summary_en": "Learn how compound interest works, how to assess risk tolerance, build global diversification, and avoid costly beginner mistakes.",
            "level": Course.Level.BEGINNER,
            "estimated_minutes": 25,
            "order": 1,
            "lessons": [
                (
                    "interes-compuesto-y-tiempo",
                    "El poder del interés compuesto y el horizonte temporal",
                    "The Power of Compound Interest and Time Horizon",
                    "El interés compuesto reinvierte las ganancias generadas en cada periodo, haciendo crecer el capital de forma exponencial. La variable más determinante no es adivinar el mercado, sino la constancia y los años invertidos.\n\nFormula clave: VF = VP × (1 + r)^n. Usa la calculadora determinista de FivalHub para modelar aportes mensuales constantes (DCA) y ver el impacto real de las comisiones e inflación.",
                    "Compound interest reinvests returns each period, allowing wealth to grow exponentially over time. Consistency and time in the market matter far more than timing the market.\n\nKey formula: FV = PV × (1 + r)^n. Use FivalHub's deterministic calculator to simulate monthly contributions (DCA) and measure the real drag of fees and inflation.",
                    8,
                ),
                (
                    "riesgo-volatilidad-y-diversificacion",
                    "Riesgo, volatilidad y diversificación entre activos",
                    "Risk, Volatility, and Cross-Asset Diversification",
                    "La volatilidad mide cuánto oscila el precio de un activo, mientras que el riesgo real es la pérdida permanente de capital. Combinar acciones globales, ETFs indexados, bonos del Tesoro y liquidez reduce la caída máxima (Max Drawdown) sin sacrificar el crecimiento a largo plazo.",
                    "Volatility measures price fluctuation, whereas true risk is permanent loss of capital. Combining global equities, index ETFs, sovereign bonds, and cash buffers reduces Max Drawdown without sacrificing long-term compounding.",
                    9,
                ),
                (
                    "dollar-cost-averaging",
                    "Estrategia DCA (aportes periódicos) vs. inversión única",
                    "Dollar-Cost Averaging (DCA) vs. Lump-Sum Investing",
                    "Invertir una cantidad fija cada mes (DCA) elimina la carga emocional de elegir el 'día perfecto', compra más participaciones cuando los mercados caen y construye disciplina financiera sostenible para cualquier presupuesto.",
                    "Investing a fixed amount every month (DCA) removes the emotional burden of picking the 'perfect entry', buys more shares during pullbacks, and creates sustainable investing discipline for any budget.",
                    8,
                ),
            ],
        },
        {
            "slug": "acciones-etfs-e-indices",
            "title_es": "Cómo Analizar Acciones, ETFs e Índices Globales",
            "title_en": "Analyzing Stocks, ETFs, and Global Indices",
            "summary_es": "Domina la diferencia entre índices como el S&P 500 o Nasdaq-100, cómo evaluar ETFs por su Expense Ratio y cómo leer ingresos, utilidad neta y EPS.",
            "summary_en": "Understand benchmark indices like the S&P 500 and Nasdaq-100, evaluate ETF expense ratios, and read revenue, net income, and diluted EPS.",
            "level": Course.Level.BEGINNER,
            "estimated_minutes": 30,
            "order": 2,
            "lessons": [
                (
                    "que-es-un-indice-y-un-etf",
                    "Qué es un índice bursátil y cómo replicarlo con ETFs",
                    "What Is a Market Index and How ETFs Replicate It",
                    "Un índice (como el S&P 500 o el EURO STOXX 50) es una cesta teórica que mide un mercado. No se compra directamente: se invierte en él mediante ETFs (como SPY, VOO o VT) que cotizan en bolsa con liquidez diaria y comisiones desde 0.03% anual.",
                    "An index (such as the S&P 500 or EURO STOXX 50) is a rules-based benchmark measuring market performance. Investors track it via ETFs (like SPY, VOO, or VT) offering intraday liquidity and expense ratios as low as 0.03%.",
                    10,
                ),
                (
                    "metricas-fundamentales-clave",
                    "Lectura esencial de fundamentales: Ingresos, Utilidad y EPS",
                    "Essential Fundamentals: Revenue, Net Income, and EPS",
                    "Al analizar una empresa en la ficha de FivalHub, revisa primero el crecimiento de ingresos (Revenue), la rentabilidad neta (Net Income) y las ganancias diluidas por acción (EPS). Desconfía de precios baratos sin respaldo en flujo de caja.",
                    "When reviewing a company in FivalHub, check Revenue trajectory, Net Income margins, and Diluted Earnings Per Share (EPS). Always pair valuation multiples with cash-flow quality.",
                    10,
                ),
                (
                    "dividendos-y-reits",
                    "Inversión por dividendos y fideicomisos inmobiliarios (REITs)",
                    "Dividend Investing and Real Estate Investment Trusts (REITs)",
                    "Los ETFs de dividendos (SCHD, VIG) y REITs (O, PLD, EQIX) reparten flujo de caja periódico. Evalúa siempre el Payout Ratio y la sostenibilidad del dividendo en lugar de perseguir el rendimiento más alto.",
                    "Dividend ETFs (SCHD, VIG) and REITs (O, PLD, EQIX) distribute recurring cash flow. Always inspect payout sustainability and balance-sheet strength rather than chasing the highest yield.",
                    10,
                ),
            ],
        },
        {
            "slug": "finanzas-personales-control",
            "title_es": "Finanzas Personales, Presupuesto y Fondo de Emergencia",
            "title_en": "Personal Finance, Budgeting, and Emergency Funds",
            "summary_es": "Estructura tu flujo de caja personal, calcula tu tasa de ahorro real, construye un fondo de emergencia en liquidez y elimina deudas caras antes de invertir.",
            "summary_en": "Structure personal cash flow, measure your true savings rate, build a liquid emergency fund, and eliminate high-interest debt before investing.",
            "level": Course.Level.BEGINNER,
            "estimated_minutes": 20,
            "order": 3,
            "lessons": [
                (
                    "regla-50-30-20-y-flujo",
                    "Control del flujo de caja y tasa de ahorro",
                    "Cash-Flow Control and Savings Rate",
                    "Tu capacidad de ahorro (Ingresos - Gastos) / Ingresos es el motor inicial de toda inversión. Registra categorías reales en el módulo de Finanzas Personales de FivalHub para detectar fugas hormiga y gastos recurrentes.",
                    "Your savings rate—(Income - Expenses) / Income—is the primary engine of wealth accumulation. Track real spending categories in FivalHub Personal Finance to eliminate silent leaks.",
                    7,
                ),
                (
                    "fondo-de-emergencia",
                    "Cómo dimensionar tu fondo de emergencia (3 a 6 meses)",
                    "Sizing Your Emergency Fund (3 to 6 Months)",
                    "Antes de asumir volatilidad en bolsa o cripto, mantén entre 3 y 6 meses de gastos esenciales en instrumentos líquidos y de bajo riesgo (cuentas remuneradas, CDTs cortos o T-Bills como SGOV/BIL).",
                    "Before taking equity or crypto volatility, hold 3 to 6 months of essential living expenses in liquid, low-volatility vehicles such as high-yield savings or short-duration T-Bills (SGOV/BIL).",
                    6,
                ),
                (
                    "gestion-de-deudas",
                    "Deuda buena vs. deuda tóxica: método Avalancha y Bola de Nieve",
                    "Good Debt vs. Toxic Debt: Avalanche and Snowball Methods",
                    "Pagar una tarjeta de crédito al 25%–35% efectivo anual equivale a obtener un retorno garantizado y libre de impuestos del 25%–35%. Prioriza liquidar deudas de alto interés con el método Avalancha.",
                    "Paying off a 25%–35% APR credit card delivers a guaranteed, tax-free 25%–35% return. Prioritize high-interest liabilities using the Debt Avalanche strategy.",
                    7,
                ),
            ],
        },
        {
            "slug": "macroeconomia-divisas-inflacion",
            "title_es": "Macroeconomía Práctica: Tasas de Interés, Inflación y Divisas",
            "title_en": "Practical Macroeconomics: Interest Rates, Inflation & FX",
            "summary_es": "Entiende cómo las decisiones de la Fed, el BCE y BanRep mueven los bonos, las bolsas y tipos de cambio como USD/COP, USD/MXN y EUR/USD.",
            "summary_en": "Understand how Fed, ECB, and central bank rate decisions drive bond yields, equity valuations, and FX pairs such as USD/COP, USD/MXN, and EUR/USD.",
            "level": Course.Level.INTERMEDIATE,
            "estimated_minutes": 25,
            "order": 4,
            "lessons": [
                (
                    "inflacion-y-poder-adquisitivo",
                    "Inflación (IPC) y rendimiento real de tus inversiones",
                    "Inflation (CPI) and Real Investment Returns",
                    "Si una inversión rinde 8% anual pero la inflación es 5%, tu ganancia real en poder adquisitivo es cercana al 2.86%. Monitorea el IPC anual de tu país en el módulo Economía de FivalHub.",
                    "If an investment earns 8% annually while inflation runs at 5%, your true purchasing-power return is roughly 2.86%. Track official CPI trends in FivalHub's Macro Economy hub.",
                    8,
                ),
                (
                    "bancos-centrales-y-bonos",
                    "Tasas de interés, rendimiento del Tesoro a 10 años (US10Y) y bolsas",
                    "Central Banks, the 10-Year Treasury Yield (US10Y), and Equities",
                    "Cuando los bancos centrales suben tasas para frenar la inflación, sube el rendimiento de los bonos (US10Y) y se encarece el crédito, presionando valoraciones de crecimiento; cuando bajan tasas, suele expandirse la liquidez.",
                    "When central banks raise policy rates to curb inflation, sovereign bond yields (US10Y) climb and discount rates rise, pressuring growth valuations; easing cycles typically expand liquidity.",
                    9,
                ),
                (
                    "riesgo-cambiario-multimoneda",
                    "Riesgo cambiario: invertir en USD desde monedas latinoamericanas",
                    "Currency Risk: Investing in USD from Emerging Currencies",
                    "Invertir en activos denominados en USD o EUR desde COP, MXN o BRL agrega exposición cambiaria: si el dólar sube frente a tu moneda local, tu patrimonio medido localmente gana un impulso adicional (y viceversa). FivalHub reconcilia tus portafolios multimoneda con tasas FX exactas.",
                    "Holding USD or EUR assets while living in COP, MXN, or BRL adds FX exposure: local currency depreciation boosts local-currency returns and vice versa. FivalHub reconciles multi-currency portfolios using exact Decimal FX rates.",
                    8,
                ),
            ],
        },
        {
            "slug": "criptomonedas-y-gestion-riesgo",
            "title_es": "Criptomonedas, Ciclos de Mercado y Gestión de Riesgo",
            "title_en": "Cryptocurrencies, Market Cycles, and Risk Management",
            "summary_es": "Cómo evaluar activos digitales (Bitcoin, Ethereum, Layer-1), entender capitalización de mercado, liquidez, custodia y tamaño máximo de posición.",
            "summary_en": "How to evaluate digital assets (Bitcoin, Ethereum, Layer-1s), understand market cap, liquidity, self-custody, and disciplined position sizing.",
            "level": Course.Level.INTERMEDIATE,
            "estimated_minutes": 25,
            "order": 5,
            "lessons": [
                (
                    "bitcoin-ethereum-y-market-cap",
                    "Por qué importa la capitalización de mercado y no solo el precio unitario",
                    "Why Market Capitalization Matters More Than Unit Price",
                    "Un token de $0.50 con 100 mil millones de unidades tiene una capitalización de $50B y puede ser más 'caro' que un activo de $200 con oferta limitada. Analiza siempre Market Cap, volumen 24h y emisión.",
                    "A $0.50 token with 100B circulating supply carries a $50B market cap and can be far larger than a $200 asset with scarce supply. Always compare market cap, 24h liquidity, and token issuance.",
                    8,
                ),
                (
                    "volatilidad-y-tamano-posicion",
                    "Gestión de tamaño de posición y drawdowns en cripto",
                    "Position Sizing and Drawdowns in Crypto Markets",
                    "Incluso Bitcoin ha experimentado retrocesos históricos superiores al 50%–70%. Definir un porcentaje acotado del portafolio total (ej. 5%–15% según perfil) y rebalancear periódicamente protege tu estabilidad financiera.",
                    "Even Bitcoin has historically endured 50%–70%+ drawdowns. Capping total portfolio allocation to your risk tolerance and rebalancing systematically protects long-term survival.",
                    8,
                ),
                (
                    "custodia-y-seguridad-operativa",
                    "Exchanges regulados, ETFs spot y autocustodia segura",
                    "Regulated Exchanges, Spot ETFs, and Safe Self-Custody",
                    "Puedes exponerte a cripto mediante ETFs regulados (como IBIT), exchanges con pruebas de reservas (Kraken, Coinbase, Binance) o hardware wallets. Nunca compartas tu frase semilla ni operes con apalancamiento excesivo.",
                    "Gain digital asset exposure through regulated spot ETFs (like IBIT), transparent exchanges (Kraken, Coinbase, Binance), or hardware wallets. Never share seed phrases or rely on excessive leverage.",
                    9,
                ),
            ],
        },
    ]

    glossary_spec = [
        ("etf", "ETF (Fondo Cotizado en Bolsa)", "ETF (Exchange-Traded Fund)", "Fondo de inversión que replica un índice o cesta de activos y cotiza en bolsa como una acción.", "Investment fund that tracks an index or basket of assets and trades on an exchange like a stock.", "INVESTING"),
        ("interes-compuesto", "Interés Compuesto", "Compound Interest", "Crecimiento exponencial del capital al reinvertir los rendimientos generados en cada periodo.", "Exponential growth achieved when investment earnings are reinvested to generate their own earnings.", "FUNDAMENTALS"),
        ("cagr", "CAGR (Tasa de Crecimiento Anual Compuesta)", "CAGR (Compound Annual Growth Rate)", "Tasa de rendimiento anualizada constante que conecta un valor inicial y uno final a lo largo de varios años.", "Smoothed annualized rate of return connecting a starting value and ending value across multiple years.", "METRICS"),
        ("volatilidad", "Volatilidad", "Volatility", "Medida estadística de la amplitud de las variaciones de precio de un activo en un periodo determinado.", "Statistical measure of how widely an asset's price fluctuates over a given time period.", "RISK"),
        ("max-drawdown", "Max Drawdown (Caída Máxima)", "Max Drawdown", "Mayor caída porcentual registrada desde un máximo histórico hasta el mínimo posterior antes de recuperarse.", "Largest peak-to-trough percentage decline experienced by an asset or portfolio before reaching a new high.", "RISK"),
        ("per", "PER (Precio / Beneficio)", "P/E Ratio (Price-to-Earnings)", "Relación entre el precio de una acción y su beneficio neto por acción (EPS); indica cuántos años de utilidades paga el mercado.", "Ratio of a company's share price to its earnings per share (EPS), showing how much investors pay per dollar of profit.", "VALUATION"),
        ("eps", "EPS (Beneficio por Acción)", "EPS (Earnings Per Share)", "Utilidad neta atribuible a los accionistas dividida entre el número de acciones en circulación.", "Net income attributable to common shareholders divided by diluted shares outstanding.", "VALUATION"),
        ("dividend-yield", "Rentabilidad por Dividendo", "Dividend Yield", "Dividendo anual pagado por acción dividido entre su precio actual, expresado en porcentaje.", "Annual dividend paid per share divided by the current share price, expressed as a percentage.", "INCOME"),
        ("reit", "REIT (Fideicomiso Inmobiliario)", "REIT (Real Estate Investment Trust)", "Compañía cotizada que posee o financia bienes raíces generadores de renta y reparte la mayoría de sus utilidades.", "Publicly traded company owning or financing income-producing real estate and distributing most taxable income as dividends.", "REAL_ESTATE"),
        ("inflacion-ipc", "Inflación (IPC)", "Inflation (CPI)", "Aumento sostenido y generalizado de los precios de bienes y servicios, que reduce el poder adquisitivo del dinero.", "Sustained rise in the general price level of goods and services, eroding purchasing power over time.", "MACRO"),
        ("tasa-de-interes", "Tasa de Política Monetaria", "Policy Interest Rate", "Tasa de referencia fijada por un banco central (Fed, BCE, BanRep) para influir en el crédito y la inflación.", "Benchmark interest rate set by a central bank (Fed, ECB, BanRep) to steer credit conditions and inflation.", "MACRO"),
        ("pib", "PIB (Producto Interno Bruto)", "GDP (Gross Domestic Product)", "Valor monetario total de todos los bienes y servicios finales producidos en un país durante un periodo.", "Total monetary value of all final goods and services produced within a country over a given period.", "MACRO"),
        ("dca", "DCA (Dollar-Cost Averaging)", "DCA (Dollar-Cost Averaging)", "Estrategia de invertir un monto fijo de manera periódica sin importar si el mercado sube o baja.", "Strategy of investing a fixed sum at regular intervals regardless of market price fluctuations.", "STRATEGY"),
        ("liquidez", "Liquidez", "Liquidity", "Facilidad y velocidad con la que un activo puede comprarse o venderse sin afectar significativamente su precio.", "Ease and speed with which an asset can be bought or sold without materially moving its market price.", "MARKETS"),
        ("spread", "Spread (Diferencial Bid-Ask)", "Bid-Ask Spread", "Diferencia entre el mejor precio de compra (bid) y el mejor precio de venta (ask) en un mercado.", "Difference between the highest price a buyer will pay (bid) and the lowest price a seller accepts (ask).", "MARKETS"),
        ("bono-tesoro", "Bono del Tesoro (Treasury)", "U.S. Treasury Bond", "Título de deuda soberana emitido por el gobierno de EE. UU., referencia global de tasa libre de riesgo.", "Sovereign debt security issued by the U.S. government, serving as the global risk-free rate benchmark.", "FIXED_INCOME"),
        ("market-cap", "Capitalización de Mercado", "Market Capitalization", "Valor total de una empresa o criptomoneda: precio actual multiplicado por la oferta circulante.", "Total market value of a public company or cryptocurrency: current price multiplied by circulating supply.", "VALUATION"),
        ("indice-bursatil", "Índice Bursátil", "Market Index", "Indicador estadístico que agrupa un conjunto representativo de activos (ej. S&P 500, DAX, IBEX 35).", "Statistical benchmark tracking the combined performance of a selected group of securities (e.g., S&P 500, DAX).", "MARKETS"),
        ("forex", "Forex (Mercado de Divisas)", "Forex (Foreign Exchange)", "Mercado global descentralizado donde se intercambian monedas nacionales en pares como EUR/USD o USD/COP.", "Global decentralized marketplace where national currencies trade in pairs such as EUR/USD or USD/COP.", "FX"),
        ("commodity", "Materia Prima (Commodity)", "Commodity", "Bien físico básico y estandarizado como oro, petróleo, gas natural, cobre o café negociado en mercados de futuros.", "Standardized physical raw material such as gold, crude oil, natural gas, copper, or coffee traded on futures exchanges.", "COMMODITIES"),
        ("vix", "VIX (Índice de Volatilidad)", "VIX (Volatility Index)", "Indicador del CBOE que estima la volatilidad esperada del S&P 500 a 30 días, conocido como 'índice del miedo'.", "CBOE gauge measuring 30-day implied volatility of S&P 500 options, often called Wall Street's fear gauge.", "RISK"),
        ("rebalanceo", "Rebalanceo de Portafolio", "Portfolio Rebalancing", "Ajuste periódico de los pesos de los activos para volver a la asignación objetivo de riesgo y rentabilidad.", "Periodic adjustment of portfolio weights back to target asset-allocation percentages.", "STRATEGY"),
        ("diversificacion", "Diversificación", "Diversification", "Distribuir el capital entre distintos sectores, geografías y clases de activos para reducir el riesgo específico.", "Spreading capital across asset classes, sectors, and geographies to reduce unsystematic risk.", "RISK"),
        ("trm", "TRM (Tasa Representativa del Mercado)", "TRM (Colombian Reference FX Rate)", "Tasa oficial de cambio diaria del dólar estadounidense expresada en pesos colombianos (USD/COP).", "Official daily reference exchange rate of the U.S. dollar expressed in Colombian pesos (USD/COP).", "FX"),
    ]

    courses_created = 0
    lessons_created = 0
    glossary_created = 0

    with transaction.atomic():
        for spec in courses_spec:
            course, was_created = Course.objects.update_or_create(
                slug=spec["slug"],
                defaults={
                    "title_es": spec["title_es"],
                    "title_en": spec["title_en"],
                    "summary_es": spec["summary_es"],
                    "summary_en": spec["summary_en"],
                    "level": spec["level"],
                    "estimated_minutes": spec["estimated_minutes"],
                    "order": spec["order"],
                    "is_published": True,
                },
            )
            if was_created:
                courses_created += 1

            for idx, (l_slug, t_es, t_en, c_es, c_en, mins) in enumerate(spec["lessons"], start=1):
                _, l_created = Lesson.objects.update_or_create(
                    course=course,
                    slug=l_slug,
                    defaults={
                        "title_es": t_es,
                        "title_en": t_en,
                        "content_es": c_es,
                        "content_en": c_en,
                        "order": idx,
                        "estimated_minutes": mins,
                    },
                )
                if l_created:
                    lessons_created += 1

        for g_slug, term_es, term_en, short_es, short_en, cat in glossary_spec:
            _, g_created = GlossaryTerm.objects.update_or_create(
                slug=g_slug,
                defaults={
                    "term_es": term_es,
                    "term_en": term_en,
                    "short_definition_es": short_es,
                    "short_definition_en": short_en,
                    "full_explanation_es": short_es,
                    "full_explanation_en": short_en,
                    "category": cat,
                    "is_published": True,
                },
            )
            if g_created:
                glossary_created += 1

    return {
        "courses_created": courses_created,
        "lessons_created": lessons_created,
        "glossary_created": glossary_created,
    }
