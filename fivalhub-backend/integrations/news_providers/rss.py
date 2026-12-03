import re
import xml.etree.ElementTree as ET
from datetime import timezone as dt_timezone
from email.utils import parsedate_to_datetime

import requests
from django.utils import timezone

from integrations.market_providers.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)
from integrations.news_providers.base import BaseNewsProvider, NormalizedNewsItem

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_WHITESPACE_RE = re.compile(r"\s+")
MAX_SUMMARY_LEN = 400


def _clean_summary(raw: str) -> str:
    text = _HTML_TAG_RE.sub(" ", raw or "")
    text = _WHITESPACE_RE.sub(" ", text).strip()
    if len(text) > MAX_SUMMARY_LEN:
        return text[: MAX_SUMMARY_LEN - 1].rstrip() + "…"
    return text


def _parse_date(raw: str | None):
    if not raw:
        return timezone.now()
    try:
        dt = parsedate_to_datetime(raw.strip())
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=dt_timezone.utc)
        return dt.astimezone(dt_timezone.utc)
    except (TypeError, ValueError):
        pass
    try:
        iso = raw.strip().replace("Z", "+00:00")
        from datetime import datetime

        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=dt_timezone.utc)
        return dt.astimezone(dt_timezone.utc)
    except ValueError:
        return timezone.now()


class RSSNewsProvider(BaseNewsProvider):
    """Free-tier RSS 2.0 / Atom aggregator storing only headline, summary, and original URL."""

    code = "rss"

    def __init__(self, timeout: int = 15):
        self.timeout = timeout

    def fetch_articles(
        self,
        *,
        feed_url: str,
        language: str = "en",
        category: str = "MARKETS",
        limit: int = 30,
    ) -> list[NormalizedNewsItem]:
        try:
            resp = requests.get(
                feed_url,
                timeout=self.timeout,
                headers={"User-Agent": "FivalHub/1.2 (+https://fivalhub.com)"},
            )
        except requests.RequestException as exc:
            raise ProviderUnavailableError(f"RSS network error: {exc}") from exc

        if resp.status_code == 429:
            raise ProviderRateLimitError("RSS feed rate limit exceeded.")
        if resp.status_code >= 500:
            raise ProviderUnavailableError(f"RSS feed server error ({resp.status_code}).")
        if resp.status_code != 200:
            raise ProviderError(f"RSS feed unexpected status {resp.status_code}.")

        try:
            root = ET.fromstring(resp.content)
        except ET.ParseError as exc:
            raise ProviderError(f"Invalid RSS/Atom XML: {exc}") from exc

        items: list[NormalizedNewsItem] = []

        # RSS 2.0 <channel><item>
        for node in root.findall(".//item")[:limit]:
            title = (node.findtext("title") or "").strip()
            link = (node.findtext("link") or "").strip()
            desc = node.findtext("description") or ""
            pub = node.findtext("pubDate")
            if not title or not link:
                continue
            items.append(
                NormalizedNewsItem(
                    title=title[:300],
                    summary=_clean_summary(desc),
                    original_url=link[:500],
                    published_at=_parse_date(pub),
                    language=language,
                    category=category,
                )
            )

        # Atom <entry> fallback
        if not items:
            atom_ns = {"atom": "http://www.w3.org/2005/Atom"}
            for entry in root.findall("atom:entry", atom_ns)[:limit]:
                title = (entry.findtext("atom:title", default="", namespaces=atom_ns) or "").strip()
                link_el = entry.find("atom:link", atom_ns)
                link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
                summary = entry.findtext("atom:summary", default="", namespaces=atom_ns) or ""
                pub = entry.findtext("atom:updated", default="", namespaces=atom_ns) or entry.findtext(
                    "atom:published", default="", namespaces=atom_ns
                )
                if not title or not link:
                    continue
                items.append(
                    NormalizedNewsItem(
                        title=title[:300],
                        summary=_clean_summary(summary),
                        original_url=link[:500],
                        published_at=_parse_date(pub),
                        language=language,
                        category=category,
                    )
                )

        return items
