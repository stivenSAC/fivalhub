from datetime import datetime, timezone
from decimal import Decimal

import httpx

from integrations.market_providers.base import (
    BaseFXProvider,
    NormalizedFXRate,
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)


class FrankfurterFXProvider(BaseFXProvider):
    code = "frankfurter"
    base_url = "https://api.frankfurter.app"

    def __init__(self, client: httpx.Client | None = None):
        self._client = client

    def fetch_latest_rates(
        self,
        base_currency: str,
        quote_currencies: list[str],
    ) -> list[NormalizedFXRate]:
        base = base_currency.upper()
        targets = [c.upper() for c in quote_currencies if c.upper() != base]
        if not targets:
            return []

        params = {"from": base, "to": ",".join(targets)}
        try:
            if self._client is not None:
                response = self._client.get(f"{self.base_url}/latest", params=params, timeout=10.0)
            else:
                with httpx.Client(timeout=10.0) as client:
                    response = client.get(f"{self.base_url}/latest", params=params)
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"Frankfurter network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("Frankfurter rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"Frankfurter server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"Frankfurter unexpected status {response.status_code}.")

        data = response.json()
        date_str = data.get("date")
        rates = data.get("rates") or {}
        if not date_str or not isinstance(rates, dict):
            raise ProviderError("Frankfurter returned malformed FX payload.")

        ts = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        return [
            NormalizedFXRate(
                base_currency=base,
                quote_currency=quote.upper(),
                rate=Decimal(str(rate_val)),
                timestamp=ts,
                is_eod=True,
            )
            for quote, rate_val in rates.items()
        ]
