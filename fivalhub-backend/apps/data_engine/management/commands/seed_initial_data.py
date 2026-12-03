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
    help = "Idempotently seed markets, exchanges, free data providers, flagship instruments, and reference quotes/history."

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
                "fundamentals": None,
            },
            {
                "slug": "bitcoin",
                "name": "Bitcoin",
                "instrument_type": Instrument.InstrumentType.CRYPTO,
                "country_code": "",
                "currency": "USD",
                "description": "Decentralized peer-to-peer digital store of value network.",
                "ticker": "BTC",
                "exchange": None,
                "provider": coingecko,
                "base_price": Decimal("94210.50"),
                "change_pct": Decimal("2.85"),
                "fundamentals": None,
            },
            {
                "slug": "ethereum",
                "name": "Ethereum",
                "instrument_type": Instrument.InstrumentType.CRYPTO,
                "country_code": "",
                "currency": "USD",
                "description": "Programmable smart-contract blockchain platform.",
                "ticker": "ETH",
                "exchange": None,
                "provider": coingecko,
                "base_price": Decimal("3320.15"),
                "change_pct": Decimal("1.15"),
                "fundamentals": None,
            },
        ]

        for entry in catalog:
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

            if not Quote.objects.filter(instrument=inst).exists():
                Quote.objects.create(
                    instrument=inst,
                    provider=entry["provider"],
                    price=entry["base_price"],
                    currency=entry["currency"],
                    change=(entry["base_price"] * entry["change_pct"] / Decimal("100")).quantize(
                        Decimal("0.01")
                    ),
                    change_percent=entry["change_pct"],
                    volume=Decimal("12500000"),
                    market_timestamp=now,
                    data_status=Quote.DataStatus.EOD,
                    validation_status=Quote.ValidationStatus.VALID,
                )

            base = entry["base_price"]
            for day_offset in range(14, 0, -1):
                ts = (now - timedelta(days=day_offset)).replace(hour=0)
                drift = Decimal(14 - day_offset - 7) * Decimal("0.004")
                close_p = (base * (Decimal("1") + drift)).quantize(Decimal("0.01"))
                open_p = (close_p * Decimal("0.994")).quantize(Decimal("0.01"))
                high_p = (close_p * Decimal("1.012")).quantize(Decimal("0.01"))
                low_p = (close_p * Decimal("0.986")).quantize(Decimal("0.01"))
                HistoricalPrice.objects.update_or_create(
                    instrument=inst,
                    provider=twelvedata,
                    interval=HistoricalPrice.Interval.D1,
                    timestamp=ts,
                    defaults={
                        "open": open_p,
                        "high": high_p,
                        "low": low_p,
                        "close": close_p,
                        "volume": Decimal("10000000"),
                    },
                )

        fx_day = now.replace(hour=0)
        for quote_ccy, rate in [
            ("EUR", Decimal("0.9215")),
            ("COP", Decimal("4380.00")),
            ("MXN", Decimal("20.15")),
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
                f"{FXRate.objects.count()} FX rates."
            )
        )
