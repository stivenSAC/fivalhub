import os
from datetime import datetime, timezone
from decimal import Decimal

import httpx

from integrations.market_providers.base import (
    BaseMarketProvider,
    NormalizedQuote,
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)


class FinnhubProvider(BaseMarketProvider):
    code = "finnhub"
    base_url = "https://finnhub.io/api/v1"

    def __init__(self, api_key: str | None = None, client: httpx.Client | None = None):
        self.api_key = api_key if api_key is not None else os.environ.get("FINNHUB_API_KEY", "")
        self._client = client

    def _get(self, path: str, params: dict) -> dict:
        query = {**params, "token": self.api_key}
        try:
            if self._client is not None:
                response = self._client.get(f"{self.base_url}{path}", params=query, timeout=10.0)
            else:
                with httpx.Client(timeout=10.0) as client:
                    response = client.get(f"{self.base_url}{path}", params=query)
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"Finnhub network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("Finnhub rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"Finnhub server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"Finnhub unexpected status {response.status_code}.")
        return response.json()

    def fetch_quote(self, symbol: str) -> NormalizedQuote:
        data = self._get("/quote", {"symbol": symbol})
        current = data.get("c")
        ts = data.get("t")
        if current is None or ts is None:
            raise ProviderError(f"Finnhub returned incomplete quote for {symbol}.")

        return NormalizedQuote(
            price=Decimal(str(current)),
            currency="USD",
            change=Decimal(str(data["d"])) if data.get("d") is not None else None,
            change_percent=Decimal(str(data["dp"])) if data.get("dp") is not None else None,
            market_timestamp=datetime.fromtimestamp(int(ts), tz=timezone.utc),
            data_status="DELAYED",
        )
