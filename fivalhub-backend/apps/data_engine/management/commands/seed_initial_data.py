import math
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.data_engine.models import DataProvider
from apps.data_engine.services import ensure_default_providers
from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.models import FXRate, HistoricalPrice, Quote
from apps.markets.models import Exchange, Market


class Command(BaseCommand):
    help = "Idempotently seed markets, exchanges, free data providers, flagship instruments (stocks, ETFs, crypto, FX), and 1Y + 24h reference history."

    @transaction.atomic
    def handle(self, *args, **options):
        ensure_default_providers()
        finnhub = DataProvider.objects.get(code="finnhub")
        coingecko = DataProvider.objects.get(code="coingecko")
        twelvedata = DataProvider.objects.get(code="twelvedata")
        frankfurter = DataProvider.objects.get(code="frankfurter")

        us_market, _ = Market.objects.get_or_create(
            code="US",
            defaults={
                "name": "United States Equities",
                "country_code": "US",
                "timezone": "America/New_York",
                "currency": "USD",
            },
        )
        eu_market, _ = Market.objects.get_or_create(
            code="EU",
            defaults={
                "name": "Eurozone Equities",
                "country_code": "DE",
                "timezone": "Europe/Berlin",
                "currency": "EUR",
            },
        )
        Market.objects.get_or_create(
            code="CRYPTO",
            defaults={
                "name": "Global Digital Assets",
                "country_code": "US",
                "timezone": "UTC",
                "currency": "USD",
            },
        )
        Market.objects.get_or_create(
            code="FOREX",
            defaults={
                "name": "Global Foreign Exchange",
                "country_code": "US",
                "timezone": "UTC",
                "currency": "USD",
            },
        )
        Market.objects.get_or_create(
            code="COMMODITIES",
            defaults={
                "name": "Global Commodities",
                "country_code": "US",
                "timezone": "UTC",
                "currency": "USD",
            },
        )

        xnas, _ = Exchange.objects.get_or_create(
            mic_code="XNAS",
            defaults={
                "market": us_market,
                "name": "NASDAQ",
                "timezone": "America/New_York",
                "website": "https://www.nasdaq.com",
            },
        )
        xnys, _ = Exchange.objects.get_or_create(
            mic_code="XNYS",
            defaults={
                "market": us_market,
                "name": "New York Stock Exchange",
                "timezone": "America/New_York",
                "website": "https://www.nyse.com",
            },
        )
        xetr, _ = Exchange.objects.get_or_create(
            mic_code="XETR",
            defaults={
                "market": eu_market,
                "name": "XETRA Frankfurt",
                "timezone": "Europe/Berlin",
                "website": "https://www.xetra.com",
            },
        )

        now = timezone.now().replace(minute=0, second=0, microsecond=0)
        catalog = [
            {
                "slug": "apple-inc",
                "name": "Apple Inc.",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Global consumer technology, hardware, and services leader.",
                "ticker": "AAPL",
                "exchange": xnas,
                "provider": finnhub,
                "base_price": Decimal("228.45"),
                "change_pct": Decimal("1.42"),
                "volatility": 0.08,
                "fundamentals": {
                    "source": "SEC EDGAR",
                    "form_type": "10-K",
                    "period_end": "2026-09-28",
                    "metrics": {
                        "revenue": "391035000000",
                        "net_income": "93736000000",
                        "eps_diluted": "6.08",
                    },
                },
            },
            {
                "slug": "microsoft-corp",
                "name": "Microsoft Corporation",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Enterprise cloud, productivity software, and AI infrastructure.",
                "ticker": "MSFT",
                "exchange": xnas,
                "provider": finnhub,
                "base_price": Decimal("418.90"),
                "change_pct": Decimal("-0.64"),
                "volatility": 0.07,
                "fundamentals": {
                    "source": "SEC EDGAR",
                    "form_type": "10-K",
                    "period_end": "2026-06-30",
                    "metrics": {
                        "revenue": "245122000000",
                        "net_income": "88136000000",
                        "eps_diluted": "11.80",
                    },
                },
            },
            {
                "slug": "nvidia-corp",
                "name": "NVIDIA Corporation",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Accelerated computing, GPUs, and artificial intelligence platforms.",
                "ticker": "NVDA",
                "exchange": xnas,
                "provider": finnhub,
                "base_price": Decimal("138.60"),
                "change_pct": Decimal("2.18"),
                "volatility": 0.14,
                "fundamentals": None,
            },
            {
                "slug": "tesla-inc",
                "name": "Tesla, Inc.",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Electric vehicles, energy storage, and autonomous driving technology.",
                "ticker": "TSLA",
                "exchange": xnas,
                "provider": finnhub,
                "base_price": Decimal("342.15"),
                "change_pct": Decimal("-1.12"),
                "volatility": 0.16,
                "fundamentals": None,
            },
            {
                "slug": "amazon-com-inc",
                "name": "Amazon.com, Inc.",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Global e-commerce, cloud computing (AWS), and digital advertising leader.",
                "ticker": "AMZN",
                "exchange": xnas,
                "provider": finnhub,
                "base_price": Decimal("212.40"),
                "change_pct": Decimal("1.08"),
                "volatility": 0.09,
                "fundamentals": None,
            },
            {
                "slug": "alphabet-inc",
                "name": "Alphabet Inc. (Google)",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Search, cloud infrastructure, YouTube, and artificial intelligence research.",
                "ticker": "GOOGL",
                "exchange": xnas,
                "provider": finnhub,
                "base_price": Decimal("176.85"),
                "change_pct": Decimal("0.74"),
                "volatility": 0.08,
                "fundamentals": None,
            },
            {
                "slug": "meta-platforms-inc",
                "name": "Meta Platforms, Inc.",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Social connectivity platforms, digital advertising, and open-weights AI.",
                "ticker": "META",
                "exchange": xnas,
                "provider": finnhub,
                "base_price": Decimal("592.30"),
                "change_pct": Decimal("1.56"),
                "volatility": 0.11,
                "fundamentals": None,
            },
            {
                "slug": "jpmorgan-chase",
                "name": "JPMorgan Chase & Co.",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Global investment banking, commercial banking, and asset management.",
                "ticker": "JPM",
                "exchange": xnys,
                "provider": finnhub,
                "base_price": Decimal("244.10"),
                "change_pct": Decimal("0.45"),
                "volatility": 0.06,
                "fundamentals": None,
            },
            {
                "slug": "visa-inc",
                "name": "Visa Inc.",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "US",
                "currency": "USD",
                "description": "Global digital payments technology network.",
                "ticker": "V",
                "exchange": xnys,
                "provider": finnhub,
                "base_price": Decimal("311.75"),
                "change_pct": Decimal("0.32"),
                "volatility": 0.05,
                "fundamentals": None,
            },
            {
                "slug": "spdr-sp-500-etf",
                "name": "SPDR S&P 500 ETF Trust",
                "instrument_type": Instrument.InstrumentType.ETF,
                "country_code": "US",
                "currency": "USD",
                "description": "Broad U.S. large-cap equity benchmark ETF tracking the S&P 500.",
                "ticker": "SPY",
                "exchange": xnys,
                "provider": finnhub,
                "base_price": Decimal("587.80"),
                "change_pct": Decimal("0.58"),
                "volatility": 0.05,
                "fundamentals": None,
            },
            {
                "slug": "invesco-qqq",
                "name": "Invesco QQQ Trust (Nasdaq-100)",
                "instrument_type": Instrument.InstrumentType.ETF,
                "country_code": "US",
                "currency": "USD",
                "description": "ETF tracking the Nasdaq-100 index of leading technology and growth companies.",
                "ticker": "QQQ",
                "exchange": xnas,
                "provider": finnhub,
                "base_price": Decimal("504.25"),
                "change_pct": Decimal("0.84"),
                "volatility": 0.07,
                "fundamentals": None,
            },
            {
                "slug": "vanguard-sp-500-etf",
                "name": "Vanguard S&P 500 ETF",
                "instrument_type": Instrument.InstrumentType.ETF,
                "country_code": "US",
                "currency": "USD",
                "description": "Low-cost index ETF tracking the S&P 500 Index.",
                "ticker": "VOO",
                "exchange": xnys,
                "provider": finnhub,
                "base_price": Decimal("541.20"),
                "change_pct": Decimal("0.55"),
                "volatility": 0.05,
                "fundamentals": None,
            },
            {
                "slug": "vanguard-total-world-etf",
                "name": "Vanguard Total World Stock ETF",
                "instrument_type": Instrument.InstrumentType.ETF,
                "country_code": "US",
                "currency": "USD",
                "description": "Global equity diversification across developed and emerging markets.",
                "ticker": "VT",
                "exchange": xnys,
                "provider": finnhub,
                "base_price": Decimal("118.45"),
                "change_pct": Decimal("0.41"),
                "volatility": 0.05,
                "fundamentals": None,
            },
            {
                "slug": "spdr-gold-shares",
                "name": "SPDR Gold Shares ETF",
                "instrument_type": Instrument.InstrumentType.ETF,
                "country_code": "US",
                "currency": "USD",
                "description": "Physically backed gold bullion exchange-traded fund.",
                "ticker": "GLD",
                "exchange": xnys,
                "provider": finnhub,
                "base_price": Decimal("246.90"),
                "change_pct": Decimal("0.62"),
                "volatility": 0.04,
                "fundamentals": None,
            },
            {
                "slug": "sap-se",
                "name": "SAP SE",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "DE",
                "currency": "EUR",
                "description": "European enterprise application software and cloud ERP provider.",
                "ticker": "SAP",
                "exchange": xetr,
                "provider": twelvedata,
                "base_price": Decimal("214.60"),
                "change_pct": Decimal("0.92"),
                "volatility": 0.06,
                "fundamentals": None,
            },
            {
                "slug": "asml-holding",
                "name": "ASML Holding N.V.",
                "instrument_type": Instrument.InstrumentType.STOCK,
                "country_code": "NL",
                "currency": "EUR",
                "description": "European semiconductor lithography systems leader.",
                "ticker": "ASML",
                "exchange": xetr,
                "provider": twelvedata,
                "base_price": Decimal("678.40"),
                "change_pct": Decimal("1.18"),
                "volatility": 0.10,
                "fundamentals": None,
            },
            {
                "slug": "bitcoin",
                "name": "Bitcoin",
                "instrument_type": Instrument.InstrumentType.CRYPTO,
                "country_code": "",
                "currency": "USD",
                "description": "Decentralized peer-to-peer digital store of value network (BTC/USD).",
                "ticker": "BTC",
                "coingecko_id": "bitcoin",
                "exchange": None,
                "provider": coingecko,
                "base_price": Decimal("94210.50"),
                "change_pct": Decimal("2.85"),
                "volatility": 0.18,
                "fundamentals": None,
            },
            {
                "slug": "ethereum",
                "name": "Ethereum",
                "instrument_type": Instrument.InstrumentType.CRYPTO,
                "country_code": "",
                "currency": "USD",
                "description": "Programmable smart-contract blockchain platform (ETH/USD).",
                "ticker": "ETH",
                "coingecko_id": "ethereum",
                "exchange": None,
                "provider": coingecko,
                "base_price": Decimal("3320.15"),
                "change_pct": Decimal("1.15"),
                "volatility": 0.16,
                "fundamentals": None,
            },
            {
                "slug": "solana",
                "name": "Solana",
                "instrument_type": Instrument.InstrumentType.CRYPTO,
                "country_code": "",
                "currency": "USD",
                "description": "High-throughput Layer-1 blockchain for DeFi and Web3 applications (SOL/USD).",
                "ticker": "SOL",
                "coingecko_id": "solana",
                "exchange": None,
                "provider": coingecko,
                "base_price": Decimal("218.70"),
                "change_pct": Decimal("3.40"),
                "volatility": 0.22,
                "fundamentals": None,
            },
            {
                "slug": "bnb",
                "name": "BNB",
                "instrument_type": Instrument.InstrumentType.CRYPTO,
                "country_code": "",
                "currency": "USD",
                "description": "Native utility asset of the BNB Chain ecosystem (BNB/USD).",
                "ticker": "BNB",
                "coingecko_id": "binancecoin",
                "exchange": None,
                "provider": coingecko,
                "base_price": Decimal("645.80"),
                "change_pct": Decimal("0.95"),
                "volatility": 0.14,
                "fundamentals": None,
            },
            {
                "slug": "xrp",
                "name": "XRP",
                "instrument_type": Instrument.InstrumentType.CRYPTO,
                "country_code": "",
                "currency": "USD",
                "description": "Cross-border settlement digital asset on the XRP Ledger (XRP/USD).",
                "ticker": "XRP",
                "coingecko_id": "ripple",
                "exchange": None,
                "provider": coingecko,
                "base_price": Decimal("2.4200"),
                "change_pct": Decimal("4.10"),
                "volatility": 0.20,
                "fundamentals": None,
            },
            {
                "slug": "eur-usd",
                "name": "Euro / US Dollar (EUR/USD)",
                "instrument_type": Instrument.InstrumentType.FOREX,
                "country_code": "EU",
                "currency": "USD",
                "description": "Major global foreign exchange pair: Euro against US Dollar.",
                "ticker": "EUR/USD",
                "exchange": None,
                "provider": frankfurter,
                "base_price": Decimal("1.0852"),
                "change_pct": Decimal("0.14"),
                "volatility": 0.025,
                "fundamentals": None,
            },
            {
                "slug": "gbp-usd",
                "name": "British Pound / US Dollar (GBP/USD)",
                "instrument_type": Instrument.InstrumentType.FOREX,
                "country_code": "GB",
                "currency": "USD",
                "description": "Major global foreign exchange pair: British Pound Sterling against US Dollar.",
                "ticker": "GBP/USD",
                "exchange": None,
                "provider": frankfurter,
                "base_price": Decimal("1.2740"),
                "change_pct": Decimal("0.09"),
                "volatility": 0.03,
                "fundamentals": None,
            },
            {
                "slug": "usd-jpy",
                "name": "US Dollar / Japanese Yen (USD/JPY)",
                "instrument_type": Instrument.InstrumentType.FOREX,
                "country_code": "JP",
                "currency": "JPY",
                "description": "Major global foreign exchange pair: US Dollar against Japanese Yen.",
                "ticker": "USD/JPY",
                "exchange": None,
                "provider": frankfurter,
                "base_price": Decimal("151.85"),
                "change_pct": Decimal("-0.28"),
                "volatility": 0.04,
                "fundamentals": None,
            },
            {
                "slug": "usd-eur",
                "name": "US Dollar / Euro (USD/EUR)",
                "instrument_type": Instrument.InstrumentType.FOREX,
                "country_code": "EU",
                "currency": "EUR",
                "description": "Foreign exchange rate: US Dollar to Euro (ECB reference).",
                "ticker": "USD/EUR",
                "exchange": None,
                "provider": frankfurter,
                "base_price": Decimal("0.9215"),
                "change_pct": Decimal("-0.12"),
                "volatility": 0.025,
                "fundamentals": None,
            },
            {
                "slug": "usd-mxn",
                "name": "US Dollar / Mexican Peso (USD/MXN)",
                "instrument_type": Instrument.InstrumentType.FOREX,
                "country_code": "MX",
                "currency": "MXN",
                "description": "Tipo de cambio del dólar estadounidense frente al peso mexicano (Forex).",
                "ticker": "USD/MXN",
                "exchange": None,
                "provider": frankfurter,
                "base_price": Decimal("20.1500"),
                "change_pct": Decimal("0.21"),
                "volatility": 0.045,
                "fundamentals": None,
            },
            {
                "slug": "usd-cop",
                "name": "US Dollar / Colombian Peso (USD/COP)",
                "instrument_type": Instrument.InstrumentType.FOREX,
                "country_code": "CO",
                "currency": "COP",
                "description": "Tipo de cambio del dólar estadounidense frente al peso colombiano (TRM / Forex).",
                "ticker": "USD/COP",
                "exchange": None,
                "provider": twelvedata,
                "base_price": Decimal("4380.00"),
                "change_pct": Decimal("0.34"),
                "volatility": 0.04,
                "fundamentals": None,
            },
            {
                "slug": "usd-brl",
                "name": "US Dollar / Brazilian Real (USD/BRL)",
                "instrument_type": Instrument.InstrumentType.FOREX,
                "country_code": "BR",
                "currency": "BRL",
                "description": "Foreign exchange pair: US Dollar against Brazilian Real.",
                "ticker": "USD/BRL",
                "exchange": None,
                "provider": frankfurter,
                "base_price": Decimal("5.8420"),
                "change_pct": Decimal("-0.19"),
                "volatility": 0.05,
                "fundamentals": None,
            },
            {
                "slug": "gold-spot",
                "name": "Gold Spot (XAU/USD)",
                "instrument_type": Instrument.InstrumentType.COMMODITY,
                "country_code": "",
                "currency": "USD",
                "description": "Spot gold troy ounce benchmark priced in US Dollars (Oro).",
                "ticker": "XAU/USD",
                "exchange": None,
                "provider": twelvedata,
                "base_price": Decimal("2675.40"),
                "change_pct": Decimal("0.68"),
                "volatility": 0.045,
                "fundamentals": None,
            },
            {
                "slug": "wti-crude-oil",
                "name": "WTI Crude Oil",
                "instrument_type": Instrument.InstrumentType.COMMODITY,
                "country_code": "US",
                "currency": "USD",
                "description": "West Texas Intermediate crude oil global energy benchmark (Petróleo).",
                "ticker": "WTI",
                "exchange": None,
                "provider": twelvedata,
                "base_price": Decimal("71.25"),
                "change_pct": Decimal("-0.54"),
                "volatility": 0.09,
                "fundamentals": None,
            },
        ]

        for idx, entry in enumerate(catalog):
            metadata = {"fundamentals": entry["fundamentals"]} if entry["fundamentals"] else {}
            inst, _ = Instrument.objects.get_or_create(
                slug=entry["slug"],
                defaults={
                    "name": entry["name"],
                    "instrument_type": entry["instrument_type"],
                    "country_code": entry["country_code"],
                    "currency": entry["currency"],
                    "description": entry["description"],
                    "metadata": metadata,
                },
            )
            InstrumentIdentifier.objects.get_or_create(
                instrument=inst,
                identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
                identifier_value=entry["ticker"],
                exchange=entry["exchange"],
                provider=entry["provider"],
            )
            if entry.get("coingecko_id"):
                InstrumentIdentifier.objects.get_or_create(
                    instrument=inst,
                    identifier_type=InstrumentIdentifier.IdentifierType.COINGECKO_ID,
                    identifier_value=entry["coingecko_id"],
                    exchange=None,
                    provider=coingecko,
                )

            precision = Decimal("0.0001") if entry["base_price"] < Decimal("10") else Decimal("0.01")
            if not Quote.objects.filter(instrument=inst).exists():
                Quote.objects.create(
                    instrument=inst,
                    provider=entry["provider"],
                    price=entry["base_price"],
                    currency=entry["currency"],
                    change=(entry["base_price"] * entry["change_pct"] / Decimal("100")).quantize(
                        precision
                    ),
                    change_percent=entry["change_pct"],
                    volume=Decimal("12500000") if entry["instrument_type"] != Instrument.InstrumentType.FOREX else None,
                    market_timestamp=now,
                    data_status=Quote.DataStatus.EOD,
                    validation_status=Quote.ValidationStatus.VALID,
                )

            # Seed 365 days of daily (1d) OHLCV + 24 hours of intraday (1h) OHLCV if not already present
            base = float(entry["base_price"])
            vol_amp = float(entry["volatility"])
            history_provider = twelvedata if entry["provider"] != coingecko else coingecko

            if HistoricalPrice.objects.filter(
                instrument=inst, interval=HistoricalPrice.Interval.D1
            ).count() < 365:
                HistoricalPrice.objects.filter(
                    instrument=inst, interval=HistoricalPrice.Interval.D1
                ).delete()
                daily_rows = []
                for day_offset in range(365, 0, -1):
                    ts = (now - timedelta(days=day_offset)).replace(hour=0)
                    progress = (365 - day_offset) / 365.0
                    wave = math.sin((day_offset + idx * 17) * 0.085) * vol_amp * 0.6
                    wave2 = math.cos((day_offset + idx * 9) * 0.03) * vol_amp * 0.4
                    trend = (progress - 0.5) * vol_amp * 0.7
                    factor = max(0.35, 1.0 + trend + wave + wave2)
                    close_p = Decimal(str(base * factor)).quantize(precision)
                    open_p = (close_p * Decimal("0.996")).quantize(precision)
                    high_p = (close_p * Decimal("1.009")).quantize(precision)
                    low_p = (close_p * Decimal("0.991")).quantize(precision)
                    daily_rows.append(
                        HistoricalPrice(
                            instrument=inst,
                            provider=history_provider,
                            interval=HistoricalPrice.Interval.D1,
                            timestamp=ts,
                            open=open_p,
                            high=high_p,
                            low=low_p,
                            close=close_p,
                            volume=(
                                Decimal("10000000")
                                if entry["instrument_type"] != Instrument.InstrumentType.FOREX
                                else None
                            ),
                        )
                    )
                HistoricalPrice.objects.bulk_create(daily_rows, ignore_conflicts=True)

            if HistoricalPrice.objects.filter(
                instrument=inst, interval=HistoricalPrice.Interval.H1
            ).count() < 24:
                hourly_rows = []
                for hour_offset in range(24, 0, -1):
                    ts = now - timedelta(hours=hour_offset)
                    wave = math.sin((hour_offset + idx * 5) * 0.5) * (vol_amp * 0.08)
                    close_p = Decimal(str(base * (1.0 + wave))).quantize(precision)
                    open_p = (close_p * Decimal("0.999")).quantize(precision)
                    high_p = (close_p * Decimal("1.002")).quantize(precision)
                    low_p = (close_p * Decimal("0.998")).quantize(precision)
                    hourly_rows.append(
                        HistoricalPrice(
                            instrument=inst,
                            provider=history_provider,
                            interval=HistoricalPrice.Interval.H1,
                            timestamp=ts,
                            open=open_p,
                            high=high_p,
                            low=low_p,
                            close=close_p,
                            volume=(
                                Decimal("450000")
                                if entry["instrument_type"] != Instrument.InstrumentType.FOREX
                                else None
                            ),
                        )
                    )
                HistoricalPrice.objects.bulk_create(hourly_rows, ignore_conflicts=True)

        fx_day = now.replace(hour=0)
        for quote_ccy, rate in [
            ("EUR", Decimal("0.9215")),
            ("GBP", Decimal("0.7849")),
            ("JPY", Decimal("151.85")),
            ("CHF", Decimal("0.8810")),
            ("CAD", Decimal("1.4025")),
            ("MXN", Decimal("20.15")),
            ("COP", Decimal("4380.00")),
            ("BRL", Decimal("5.8420")),
        ]:
            FXRate.objects.update_or_create(
                base_currency="USD",
                quote_currency=quote_ccy,
                timestamp=fx_day,
                provider=frankfurter,
                defaults={"rate": rate, "is_eod": True},
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: {Market.objects.count()} markets, "
                f"{Exchange.objects.count()} exchanges, "
                f"{Instrument.objects.count()} instruments, "
                f"{HistoricalPrice.objects.count()} historical candles, "
                f"{FXRate.objects.count()} FX rates."
            )
        )
