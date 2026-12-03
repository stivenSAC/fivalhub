from django.db.models import Q, QuerySet

from apps.news.models import NewsArticle, NewsSource


def list_active_news_sources() -> QuerySet[NewsSource]:
    return NewsSource.objects.filter(status=NewsSource.Status.ACTIVE).order_by("name")


def list_news_articles(
    *,
    language: str | None = None,
    category: str | None = None,
    instrument_slug: str | None = None,
    source_code: str | None = None,
    query: str | None = None,
    limit: int = 50,
) -> QuerySet[NewsArticle]:
    qs = (
        NewsArticle.objects.filter(source__status=NewsSource.Status.ACTIVE)
        .select_related("source")
        .prefetch_related("related_instruments")
    )
    if language:
        qs = qs.filter(language=language.lower())
    if category:
        qs = qs.filter(category=category.upper())
    if instrument_slug:
        qs = qs.filter(related_instruments__slug=instrument_slug)
    if source_code:
        qs = qs.filter(source__code=source_code)
    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(summary__icontains=query))
    return qs.distinct().order_by("-published_at")[:limit]
