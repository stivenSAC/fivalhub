import os
from datetime import datetime, timezone
from decimal import Decimal

import httpx

from integrations.market_providers.base import (
    BaseMarketProvider,
    NormalizedCandle,
    NormalizedQuote,
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)

INTERVAL_MAP = {
    "1m": "1min",
    "1h": "1h",
    "1d": "1day",
    "1wk": "1week",
}


class TwelveDataProvider(BaseMarketProvider):
    code = "twelvedata"
    base_url = "https://api.twelvedata.com"

    def __init__(self, api_key: str | None = None, client: httpx.Client | None = None):
        self.api_key = api_key if api_key is not None else os.environ.get("TWELVEDATA_API_KEY", "")
        self._client = client

    def _get(self, path: str, params: dict) -> dict:
        query = {**params, "apikey": self.api_key}
        try:
            if self._client is not None:
                response = self._client.get(f"{self.base_url}{path}", params=query, timeout=10.0)
            else:
                with httpx.Client(timeout=10.0) as client:
                    response = client.get(f"{self.base_url}{path}", params=query)
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"TwelveData network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("TwelveData rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"TwelveData server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"TwelveData unexpected status {response.status_code}.")

        data = response.json()
        if data.get("status") == "error":
            if data.get("code") == 429:
                raise ProviderRateLimitError(data.get("message", "TwelveData quota exceeded."))
            raise ProviderError(data.get("message", "TwelveData error response."))
        return data

    def fetch_quote(self, symbol: str) -> NormalizedQuote:
        candles = self.fetch_history(symbol=symbol, interval="1d", limit=1)
        if not candles:
            raise ProviderError(f"TwelveData returned no data for {symbol}.")
        latest = candles[-1]
        return NormalizedQuote(
            price=latest.close,
            currency="USD",
            volume=latest.volume,
            market_timestamp=latest.timestamp,
            data_status="EOD",
        )

    def fetch_history(
        self,
        symbol: str,
        interval: str = "1d",
        limit: int = 30,
    ) -> list[NormalizedCandle]:
        td_interval = INTERVAL_MAP.get(interval, "1day")
        data = self._get(
            "/time_series",
            {"symbol": symbol, "interval": td_interval, "outputsize": str(limit)},
        )
        values = data.get("values") or []
        candles: list[NormalizedCandle] = []
        for item in values:
            dt_str = item["datetime"]
            fmt = "%Y-%m-%d %H:%M:%S" if " " in dt_str else "%Y-%m-%d"
            ts = datetime.strptime(dt_str, fmt).replace(tzinfo=timezone.utc)
            candles.append(
                NormalizedCandle(
                    interval=interval,
                    timestamp=ts,
                    open=Decimal(str(item["open"])),
                    high=Decimal(str(item["high"])),
                    low=Decimal(str(item["low"])),
                    close=Decimal(str(item["close"])),
                    volume=Decimal(str(item["volume"])) if item.get("volume") else None,
                )
            )
        candles.sort(key=lambda c: c.timestamp)
        return candles
