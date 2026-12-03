from celery import shared_task

from apps.data_engine.services import single_flight_lock
from apps.news.models import NewsArticle, NewsSource
from apps.news.services import ingest_news_source
from integrations.market_providers.base import ProviderUnavailableError
from integrations.news_providers.rss import RSSNewsProvider


@shared_task(
    bind=True,
    soft_time_limit=60,
    time_limit=120,
    autoretry_for=(ProviderUnavailableError,),
    retry_backoff=True,
    max_retries=3,
)
def sync_news_source_task(
    self,
    source_id: str,
    language: str = "en",
    category: str = NewsArticle.Category.MARKETS,
    limit: int = 30,
) -> int:
    source = NewsSource.objects.filter(
        id=source_id, status=NewsSource.Status.ACTIVE
    ).first()
    if source is None:
        return 0
    with single_flight_lock(f"news:{source.code}", timeout=60) as acquired:
        if not acquired:
            return 0
        return ingest_news_source(
            source=source,
            adapter=RSSNewsProvider(),
            language=language,
            category=category,
            limit=limit,
        )
