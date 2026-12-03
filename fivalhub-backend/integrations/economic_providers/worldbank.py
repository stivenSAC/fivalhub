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


class WorldBankProvider(BaseEconomicProvider):
    """100% free, no-API-key adapter for World Bank Open Data v2."""

    code = "world_bank"
    BASE_URL = "https://api.worldbank.org/v2"

    def __init__(self, timeout: int = 15):
        self.timeout = timeout

    def fetch_observations(
        self,
        *,
        series_code: str,
        country_code: str = "US",
        limit: int = 60,
    ) -> list[NormalizedEconomicObservation]:
        url = f"{self.BASE_URL}/country/{country_code.upper()}/indicator/{series_code}"
        params = {"format": "json", "per_page": limit}
        try:
            resp = requests.get(url, params=params, timeout=self.timeout)
        except requests.RequestException as exc:
            raise ProviderUnavailableError(f"World Bank network error: {exc}") from exc

        if resp.status_code == 429:
            raise ProviderRateLimitError("World Bank rate limit exceeded.")
        if resp.status_code >= 500:
            raise ProviderUnavailableError(f"World Bank server error ({resp.status_code}).")
        if resp.status_code != 200:
            raise ProviderError(f"World Bank unexpected status {resp.status_code}.")

        payload = resp.json()
        if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
            return []

        results: list[NormalizedEconomicObservation] = []
        for item in payload[1]:
            raw_val = item.get("value")
            raw_year = item.get("date")
            if raw_val is None or not raw_year:
                continue
            try:
                val = Decimal(str(raw_val))
                year_int = int(str(raw_year)[:4])
                period_dt = date(year_int, 12, 31)
            except (InvalidOperation, ValueError):
                continue

            results.append(
                NormalizedEconomicObservation(
                    period_date=period_dt,
                    value=val,
                    publication_date=None,
                )
            )

        results.sort(key=lambda o: o.period_date)
        return results
