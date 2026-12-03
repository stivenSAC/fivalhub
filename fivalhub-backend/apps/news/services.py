import hashlib
import re

from django.db import transaction

from apps.data_engine.services import (
    is_circuit_open,
    record_provider_failure,
    reset_circuit,
)
from apps.instruments.models import InstrumentIdentifier
from apps.news.models import NewsArticle, NewsSource
from integrations.market_providers.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)
from integrations.news_providers.base import BaseNewsProvider

_HTML_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
MAX_SUMMARY_CHARS = 400


def compute_content_hash(original_url: str) -> str:
    return hashlib.sha256(original_url.strip().encode("utf-8")).hexdigest()


def sanitize_summary(raw_summary: str) -> str:
    """Enforce summary-only storage (never store full copyrighted article bodies)."""
    cleaned = _WS_RE.sub(" ", _HTML_RE.sub(" ", raw_summary or "")).strip()
    if len(cleaned) > MAX_SUMMARY_CHARS:
        return cleaned[: MAX_SUMMARY_CHARS - 1].rstrip() + "…"
    return cleaned


def ingest_news_source(
    *,
    source: NewsSource,
    adapter: BaseNewsProvider,
    language: str = "en",
    category: str = NewsArticle.Category.MARKETS,
    limit: int = 30,
) -> int:
    if source.status != NewsSource.Status.ACTIVE or not source.feed_url:
        return 0
    if is_circuit_open(f"news:{source.code}"):
        return 0

    try:
        items = adapter.fetch_articles(
            feed_url=source.feed_url,
            language=language,
            category=category,
            limit=limit,
        )
    except (ProviderRateLimitError, ProviderUnavailableError, ProviderError):
        record_provider_failure(f"news:{source.code}")
        raise

    reset_circuit(f"news:{source.code}")
    created_count = 0

    with transaction.atomic():
        for item in items:
            c_hash = compute_content_hash(item.original_url)
            article, created = NewsArticle.objects.get_or_create(
                content_hash=c_hash,
                defaults={
                    "source": source,
                    "title": item.title[:300],
                    "summary": sanitize_summary(item.summary),
                    "original_url": item.original_url[:500],
                    "published_at": item.published_at,
                    "language": item.language[:5].lower(),
                    "category": item.category,
                },
            )
            if created:
                created_count += 1
                if item.related_tickers:
                    inst_ids = list(
                        InstrumentIdentifier.objects.filter(
                            identifier_type=InstrumentIdentifier.IdentifierType.TICKER,
                            identifier_value__in=[t.upper() for t in item.related_tickers],
                        ).values_list("instrument_id", flat=True)
                    )
                    if inst_ids:
                        article.related_instruments.set(inst_ids)

    return created_count
