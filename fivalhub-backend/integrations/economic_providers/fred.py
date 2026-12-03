import os
from datetime import date
from decimal import Decimal, InvalidOperation

import requests

from integrations.economic_providers.base import (
    BaseEconomicProvider,
    NormalizedEconomicObservation,
)
from integrations.market_providers.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)


class FREDProvider(BaseEconomicProvider):
    """Free-tier adapter for Federal Reserve Economic Data (FRED)."""

    code = "fred"
    BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

    def __init__(self, api_key: str | None = None, timeout: int = 15):
        self.api_key = api_key if api_key is not None else os.environ.get("FRED_API_KEY", "")
        self.timeout = timeout

    def fetch_observations(
        self,
        *,
        series_code: str,
        country_code: str = "US",
        limit: int = 120,
    ) -> list[NormalizedEconomicObservation]:
        if not self.api_key:
            raise ProviderUnavailableError("FRED_API_KEY is not configured.")

        params = {
            "series_id": series_code,
            "api_key": self.api_key,
            "file_type": "json",
            "sort_order": "desc",
            "limit": limit,
        }
        try:
            resp = requests.get(self.BASE_URL, params=params, timeout=self.timeout)
        except requests.RequestException as exc:
            raise ProviderUnavailableError(f"FRED network error: {exc}") from exc

        if resp.status_code == 429:
            raise ProviderRateLimitError("FRED rate limit exceeded.")
        if resp.status_code >= 500:
            raise ProviderUnavailableError(f"FRED server error ({resp.status_code}).")
        if resp.status_code != 200:
            raise ProviderError(f"FRED unexpected status {resp.status_code}.")

        payload = resp.json()
        raw_obs = payload.get("observations") or []
        results: list[NormalizedEconomicObservation] = []
        for item in raw_obs:
            raw_val = item.get("value")
            if raw_val in (None, "", "."):
                continue
            try:
                val = Decimal(str(raw_val))
                period_dt = date.fromisoformat(item["date"])
            except (InvalidOperation, KeyError, ValueError):
                continue

            pub_dt = None
            raw_pub = item.get("realtime_start")
            if raw_pub:
                try:
                    pub_dt = date.fromisoformat(raw_pub)
                except ValueError:
                    pub_dt = None

            results.append(
                NormalizedEconomicObservation(
                    period_date=period_dt,
                    value=val,
                    publication_date=pub_dt,
                )
            )

        results.sort(key=lambda o: o.period_date)
        return results
