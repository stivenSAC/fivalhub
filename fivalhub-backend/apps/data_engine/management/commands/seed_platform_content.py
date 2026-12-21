from django.core.management.base import BaseCommand

from apps.data_engine.platform_sync import (
    seed_academy,
    seed_brokers,
    seed_economic_calendar,
    seed_economic_indicators,
    seed_news_sources,
    sync_all_rss_news,
    sync_world_bank_indicators,
)


class Command(BaseCommand):
    help = (
        "Idempotently seed News RSS sources, World Bank macro indicators, "
        "Economic Calendar events, Brokers directory, and Financial Academy "
        "(courses, lessons, glossary). Pass --sync-live to also fetch live RSS & World Bank data."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--sync-live",
            action="store_true",
            help="Also execute live RSS news and World Bank macro data ingestion.",
        )

    def handle(self, *args, **options):
        news_sources = seed_news_sources()
        econ_indicators = seed_economic_indicators()
        cal_created = seed_economic_calendar()
        brokers_created = seed_brokers()
        academy_res = seed_academy()

        self.stdout.write(
            f"Seeded definitions: {len(news_sources)} RSS sources, "
            f"{len(econ_indicators)} macro indicators, {cal_created} calendar events, "
            f"{brokers_created} brokers, academy={academy_res}"
        )

        if options["sync_live"]:
            rss_res = sync_all_rss_news(limit_per_source=20)
            self.stdout.write(f"Live RSS sync: {rss_res}")
            wb_res = sync_world_bank_indicators(limit_per_indicator=20)
            self.stdout.write(f"Live World Bank sync: {wb_res}")

        self.stdout.write(self.style.SUCCESS("Platform content setup complete."))
