from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


class ProviderError(Exception):
    """Base error raised by external market data providers."""


class ProviderRateLimitError(ProviderError):
    """Raised when an external provider returns HTTP 429 or quota exceeded."""


class ProviderUnavailableError(ProviderError):
    """Raised when an external provider times out or returns 5xx."""


@dataclass(frozen=True)
class NormalizedQuote:
    price: Decimal
    currency: str
    market_timestamp: datetime
    change: Decimal | None = None
    change_percent: Decimal | None = None
    volume: Decimal | None = None
    data_status: str = "DELAYED"


@dataclass(frozen=True)
class NormalizedCandle:
    interval: str
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    adjusted_close: Decimal | None = None
    volume: Decimal | None = None


@dataclass(frozen=True)
class NormalizedFXRate:
    base_currency: str
    quote_currency: str
    rate: Decimal
    timestamp: datetime
    is_eod: bool = True


class BaseMarketProvider(ABC):
    code: str

    @abstractmethod
    def fetch_quote(self, symbol: str) -> NormalizedQuote:
        raise NotImplementedError

    def fetch_history(
        self,
        symbol: str,
        interval: str = "1d",
        limit: int = 30,
    ) -> list[NormalizedCandle]:
        raise NotImplementedError


class BaseFXProvider(ABC):
    code: str

    @abstractmethod
    def fetch_latest_rates(
        self,
        base_currency: str,
        quote_currencies: list[str],
    ) -> list[NormalizedFXRate]:
        raise NotImplementedError
