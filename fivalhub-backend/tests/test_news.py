from unittest.mock import MagicMock, patch

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APIClient

from apps.instruments.models import Instrument
from apps.news.models import NewsArticle, NewsSource
from apps.news.services import MAX_SUMMARY_CHARS, ingest_news_source
from integrations.market_providers.base import (
    ProviderRateLimitError,
    ProviderUnavailableError,
)
from integrations.news_providers.rss import RSSNewsProvider


def _mock_xml_response(status_code: int, xml_body: bytes):
    resp = MagicMock()
    resp.status_code = status_code
    resp.content = xml_body
    return resp


def test_rss_adapter_parses_rss_and_atom_truncates_summary_and_handles_errors() -> None:
    adapter = RSSNewsProvider()
    long_body = "<p>" + ("Financial markets rally on strong earnings. " * 25) + "</p>"
    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0"><channel>
      <item>
        <title>Markets Rally</title>
        <link>https://example.com/articles/markets-rally</link>
        <description><![CDATA[{long_body}]]></description>
        <pubDate>Tue, 02 Dec 2026 14:30:00 GMT</pubDate>
      </item>
    </channel></rss>""".encode("utf-8")

    with patch("integrations.news_providers.rss.requests.get") as mock_get:
        mock_get.return_value = _mock_xml_response(200, rss_xml)
        items = adapter.fetch_articles(feed_url="https://example.com/rss")

    assert len(items) == 1
    assert items[0].title == "Markets Rally"
    assert items[0].original_url == "https://example.com/articles/markets-rally"
    assert "<p>" not in items[0].summary
    assert len(items[0].summary) <= MAX_SUMMARY_CHARS

    atom_xml = b"""<?xml version="1.0" encoding="utf-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <title>Central Bank Holds Rates</title>
        <link href="https://example.com/atom/rates"/>
        <summary>Rates unchanged in Q4.</summary>
        <updated>2026-12-02T15:00:00Z</updated>
      </entry>
    </feed>"""
    with patch("integrations.news_providers.rss.requests.get") as mock_get:
        mock_get.return_value = _mock_xml_response(200, atom_xml)
        atom_items = adapter.fetch_articles(feed_url="https://example.com/atom")
    assert len(atom_items) == 1
    assert atom_items[0].title == "Central Bank Holds Rates"

    with patch("integrations.news_providers.rss.requests.get") as mock_get:
        mock_get.return_value = _mock_xml_response(429, b"")
        with pytest.raises(ProviderRateLimitError):
            adapter.fetch_articles(feed_url="https://example.com/rss")

    with patch("integrations.news_providers.rss.requests.get") as mock_get:
        mock_get.return_value = _mock_xml_response(503, b"")
        with pytest.raises(ProviderUnavailableError):
            adapter.fetch_articles(feed_url="https://example.com/rss")


@pytest.mark.django_db
def test_news_ingestion_dedup_licensing_and_public_api() -> None:
    cache.clear()
    active_source = NewsSource.objects.create(
        name="Reuters Finance RSS",
        code="reuters_rss",
        website="https://www.reuters.com",
        feed_url="https://www.reuters.com/finance/rss",
        license_type="RSS_SUMMARY_ONLY",
        attribution_required=True,
        status=NewsSource.Status.ACTIVE,
    )
    paused_source = NewsSource.objects.create(
        name="Paused Wire",
        code="paused_wire",
        website="https://paused.example.com",
        feed_url="https://paused.example.com/rss",
        status=NewsSource.Status.PAUSED,
    )

    aapl = Instrument.objects.create(
        instrument_type=Instrument.InstrumentType.STOCK,
        name="Apple Inc.",
        slug="apple-inc",
        country_code="US",
        currency="USD",
    )

    rss_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0"><channel>
      <item>
        <title>Apple Reports Record Quarter</title>
        <link>https://www.reuters.com/apple-q4</link>
        <description>Summary of Apple Q4 earnings release.</description>
        <pubDate>Tue, 02 Dec 2026 16:00:00 GMT</pubDate>
      </item>
    </channel></rss>"""

    with patch("integrations.news_providers.rss.requests.get") as mock_get:
        mock_get.return_value = _mock_xml_response(200, rss_xml)
        first_count = ingest_news_source(
            source=active_source,
            adapter=RSSNewsProvider(),
            language="en",
            category=NewsArticle.Category.EARNINGS,
        )
        # Second run with same URL must deduplicate via content_hash
        second_count = ingest_news_source(
            source=active_source,
            adapter=RSSNewsProvider(),
            language="en",
            category=NewsArticle.Category.EARNINGS,
        )

    assert first_count == 1
    assert second_count == 0

    # Paused source is skipped
    assert ingest_news_source(source=paused_source, adapter=RSSNewsProvider()) == 0

    article = NewsArticle.objects.get()
    article.related_instruments.add(aapl)

    client = APIClient()
    res = client.get(reverse("news-list"), {"category": "EARNINGS", "instrument": "apple-inc"})
    assert res.status_code == 200
    body = res.json()
    assert len(body) == 1
    assert body[0]["source_name"] == "Reuters Finance RSS"
    assert body[0]["source_website"] == "https://www.reuters.com"
    assert body[0]["original_url"] == "https://www.reuters.com/apple-q4"
    assert body[0]["license_type"] == "RSS_SUMMARY_ONLY"
    assert body[0]["attribution_required"] is True
    assert body[0]["related_instruments"][0]["slug"] == "apple-inc"

    # Invalid category filter -> 400
    assert client.get(reverse("news-list"), {"category": "INVALID"}).status_code == 400

    # Sources endpoint only lists ACTIVE sources
    sources = client.get(reverse("news-sources")).json()
    assert len(sources) == 1
    assert sources[0]["code"] == "reuters_rss"

    # Disabling source hides its articles immediately from public API
    active_source.status = NewsSource.Status.DISABLED
    active_source.save(update_fields=["status"])
    assert client.get(reverse("news-list")).json() == []


@pytest.mark.django_db
def test_openapi_schema_includes_news_endpoints() -> None:
    client = APIClient()
    res = client.get(reverse("schema"), {"format": "json"})
    assert res.status_code == 200
    paths = res.json()["paths"]
    assert "/api/v1/news/" in paths
    assert "/api/v1/news/sources/" in paths
