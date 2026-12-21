from django.core.management.base import BaseCommand

from apps.data_engine.sync_services import (
    sync_global_fx_rates,
    sync_top_cryptos,
    sync_yahoo_instruments,
    upsert_curated_catalog_instruments,
)
from apps.instruments.models import Instrument
from apps.market_data.models import FXRate, HistoricalPrice, Quote


class Command(BaseCommand):
    help = (
        "Idempotently populate and sync FivalHub's global multi-asset catalog "
        "(Global Indices, US/EU/LATAM/Asia Stocks, ETFs, REITs, Bonds, Commodities, "
        "Forex, and Top 250 Cryptocurrencies) using $0 free-tier providers."
    )

    def add_arguments(self, parser):
        parser.add_argument("--cryptos", type=int, default=250, help="Number of top CoinGecko cryptos to sync (max 250).")
        parser.add_argument("--only-priority", action="store_true", help="Only fetch live Yahoo quotes for flagship priority instruments.")
        parser.add_argument("--no-history", action="store_true", help="Skip 1Y historical OHLCV backfill for Yahoo instruments.")
        parser.add_argument("--delay", type=float, default=0.15, help="Polite delay in seconds between Yahoo requests.")
        parser.add_argument("--skip-cryptos", action="store_true", help="Skip CoinGecko batch sync.")
        parser.add_argument("--skip-yahoo", action="store_true", help="Skip Yahoo Finance live sync (still upserts catalog metadata).")
        parser.add_argument("--skip-fx", action="store_true", help="Skip Frankfurter + Open ER-API FX sync.")

    def handle(self, *args, **options):
        upsert_curated_catalog_instruments()
        self.stdout.write(f"Catalog metadata ensured ({Instrument.objects.count()} total instruments in DB).")

        if not options["skip_cryptos"]:
            cg_res = sync_top_cryptos(per_page=options["cryptos"])
            self.stdout.write(f"CoinGecko Top {options['cryptos']}: {cg_res}")

        if not options["skip_fx"]:
            fx_res = sync_global_fx_rates()
            self.stdout.write(f"Global FX sync: {fx_res}")

        if not options["skip_yahoo"]:
            yh_res = sync_yahoo_instruments(
                only_priority=options["only_priority"],
                include_history=not options["no_history"],
                delay_seconds=options["delay"],
            )
            self.stdout.write(f"Yahoo Finance sync: {yh_res}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Global sync complete: {Instrument.objects.count()} instruments, "
                f"{Quote.objects.count()} quotes, {HistoricalPrice.objects.count()} candles, "
                f"{FXRate.objects.count()} FX rates."
            )
        )
