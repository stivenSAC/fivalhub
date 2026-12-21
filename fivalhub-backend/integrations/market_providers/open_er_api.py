from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation

import httpx

from integrations.market_providers.base import (
    BaseFXProvider,
    NormalizedFXRate,
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)


class OpenERAPIProvider(BaseFXProvider):
    """Zero-API-key global FX provider covering 150+ currencies including LATAM (COP, MXN, BRL, CLP, PEN, ARS)."""

    code = "open_er_api"
    base_url = "https://open.er-api.com/v6"

    def __init__(self, client: httpx.Client | None = None, timeout: float = 10.0):
        self._client = client
        self.timeout = timeout

    def fetch_latest_rates(
        self,
        base_currency: str,
        quote_currencies: list[str],
    ) -> list[NormalizedFXRate]:
        base = base_currency.upper()
        targets = {c.upper() for c in quote_currencies if c.upper() != base}
        if not targets:
            return []

        url = f"{self.base_url}/latest/{base}"
        try:
            if self._client is not None:
                response = self._client.get(url, timeout=self.timeout)
            else:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.get(url)
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"Open ER-API network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("Open ER-API rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"Open ER-API server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"Open ER-API unexpected status {response.status_code}.")

        data = response.json()
        if data.get("result") != "success":
            raise ProviderError(f"Open ER-API error payload: {data.get('error-type', 'unknown')}")

        rates_map = data.get("rates") or {}
        ts_unix = data.get("time_last_update_unix")
        ts = (
            datetime.fromtimestamp(int(ts_unix), tz=UTC)
            if ts_unix is not None
            else datetime.now(tz=UTC)
        )

        results: list[NormalizedFXRate] = []
        for quote in sorted(targets):
            raw_val = rates_map.get(quote)
            if raw_val is None:
                continue
            try:
                rate_dec = Decimal(str(raw_val))
            except (InvalidOperation, ValueError):
                continue
            if rate_dec <= Decimal("0"):
                continue
            results.append(
                NormalizedFXRate(
                    base_currency=base,
                    quote_currency=quote,
                    rate=rate_dec,
                    timestamp=ts,
                    is_eod=True,
                )
            )
        return results
