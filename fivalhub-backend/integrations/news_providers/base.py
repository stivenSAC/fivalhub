from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class NormalizedNewsItem:
    title: str
    summary: str
    original_url: str
    published_at: datetime
    language: str = "en"
    category: str = "MARKETS"
    related_tickers: tuple[str, ...] = field(default_factory=tuple)


class BaseNewsProvider(ABC):
    code: str

    @abstractmethod
    def fetch_articles(
        self,
        *,
        feed_url: str,
        language: str = "en",
        category: str = "MARKETS",
        limit: int = 30,
    ) -> list[NormalizedNewsItem]:
        raise NotImplementedError
