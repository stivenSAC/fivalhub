import os
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation

import httpx

from integrations.market_providers.base import (
    BaseMarketProvider,
    NormalizedCandle,
    NormalizedQuote,
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)


@dataclass(frozen=True)
class CoinGeckoMarketItem:
    coin_id: str
    symbol: str
    name: str
    price: Decimal
    change_24h: Decimal | None = None
    change_percent_24h: Decimal | None = None
    volume_24h: Decimal | None = None
    market_cap: Decimal | None = None
    market_cap_rank: int | None = None
    market_timestamp: datetime | None = None


class CoinGeckoProvider(BaseMarketProvider):
    code = "coingecko"
    base_url = "https://api.coingecko.com/api/v3"

    def __init__(self, api_key: str | None = None, client: httpx.Client | None = None):
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        self._client = client

    def fetch_top_markets(
        self,
        *,
        per_page: int = 250,
        page: int = 1,
        vs_currency: str = "usd",
    ) -> list["CoinGeckoMarketItem"]:
        headers = {"x-cg-demo-api-key": self.api_key} if self.api_key else {}
        params = {
            "vs_currency": vs_currency.lower(),
            "order": "market_cap_desc",
            "per_page": str(min(max(per_page, 1), 250)),
            "page": str(max(page, 1)),
            "sparkline": "false",
            "price_change_percentage": "24h",
        }
        try:
            if self._client is not None:
                response = self._client.get(
                    f"{self.base_url}/coins/markets",
                    params=params,
                    headers=headers,
                    timeout=15.0,
                )
            else:
                with httpx.Client(timeout=15.0) as client:
                    response = client.get(
                        f"{self.base_url}/coins/markets",
                        params=params,
                        headers=headers,
                    )
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"CoinGecko network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("CoinGecko rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"CoinGecko server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"CoinGecko unexpected status {response.status_code}.")

        rows = response.json()
        if not isinstance(rows, list):
            raise ProviderError("CoinGecko /coins/markets returned unexpected payload.")

        items: list[CoinGeckoMarketItem] = []
        now_utc = datetime.now(tz=UTC)
        for row in rows:
            coin_id = (row.get("id") or "").strip().lower()
            symbol = (row.get("symbol") or "").strip().upper()
            name = (row.get("name") or "").strip()
            raw_price = row.get("current_price")
            if not coin_id or not symbol or not name or raw_price is None:
                continue
            try:
                price = Decimal(str(raw_price))
            except (InvalidOperation, ValueError):
                continue
            if price <= Decimal("0"):
                continue

            def _opt_dec(val) -> Decimal | None:
                if val is None:
                    return None
                try:
                    return Decimal(str(val))
                except (InvalidOperation, ValueError):
                    return None

            last_upd_raw = row.get("last_updated")
            market_ts = now_utc
            if isinstance(last_upd_raw, str) and last_upd_raw:
                try:
                    market_ts = datetime.fromisoformat(last_upd_raw.replace("Z", "+00:00")).astimezone(UTC)
                except ValueError:
                    market_ts = now_utc

            items.append(
                CoinGeckoMarketItem(
                    coin_id=coin_id,
                    symbol=symbol,
                    name=name[:200],
                    price=price,
                    change_24h=_opt_dec(row.get("price_change_24h")),
                    change_percent_24h=_opt_dec(row.get("price_change_percentage_24h")),
                    volume_24h=_opt_dec(row.get("total_volume")),
                    market_cap=_opt_dec(row.get("market_cap")),
                    market_cap_rank=row.get("market_cap_rank"),
                    market_timestamp=market_ts,
                )
            )
        return items

    def fetch_quote(self, symbol: str) -> NormalizedQuote:
        coin_id = symbol.lower()
        headers = {"x-cg-demo-api-key": self.api_key} if self.api_key else {}
        params = {
            "ids": coin_id,
            "vs_currencies": "usd",
            "include_24hr_change": "true",
            "include_24hr_vol": "true",
            "include_last_updated_at": "true",
        }
        try:
            if self._client is not None:
                response = self._client.get(
                    f"{self.base_url}/simple/price",
                    params=params,
                    headers=headers,
                    timeout=10.0,
                )
            else:
                with httpx.Client(timeout=10.0) as client:
                    response = client.get(
                        f"{self.base_url}/simple/price",
                        params=params,
                        headers=headers,
                    )
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"CoinGecko network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("CoinGecko rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"CoinGecko server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"CoinGecko unexpected status {response.status_code}.")

        payload = response.json().get(coin_id)
        if not payload or payload.get("usd") is None:
            raise ProviderError(f"CoinGecko returned no price for {coin_id}.")

        ts = payload.get("last_updated_at")
        market_ts = (
            datetime.fromtimestamp(int(ts), tz=UTC)
            if ts is not None
            else datetime.now(tz=UTC)
        )
        return NormalizedQuote(
            price=Decimal(str(payload["usd"])),
            currency="USD",
            change_percent=(
                Decimal(str(payload["usd_24h_change"]))
                if payload.get("usd_24h_change") is not None
                else None
            ),
            volume=(
                Decimal(str(payload["usd_24h_vol"]))
                if payload.get("usd_24h_vol") is not None
                else None
            ),
            market_timestamp=market_ts,
            data_status="DELAYED",
        )

    def fetch_history(
        self,
        symbol: str,
        interval: str = "1d",
        limit: int = 365,
    ) -> list[NormalizedCandle]:
        coin_id = symbol.lower()
        headers = {"x-cg-demo-api-key": self.api_key} if self.api_key else {}
        days = 1 if interval == "1h" else min(max(limit, 1), 365)
        params = {
            "vs_currency": "usd",
            "days": str(days),
        }
        try:
            if self._client is not None:
                response = self._client.get(
                    f"{self.base_url}/coins/{coin_id}/market_chart",
                    params=params,
                    headers=headers,
                    timeout=10.0,
                )
            else:
                with httpx.Client(timeout=10.0) as client:
                    response = client.get(
                        f"{self.base_url}/coins/{coin_id}/market_chart",
                        params=params,
                        headers=headers,
                    )
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"CoinGecko network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("CoinGecko rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"CoinGecko server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"CoinGecko unexpected status {response.status_code}.")

        data = response.json()
        prices = data.get("prices") or []
        volumes_by_ts = {int(ts): Decimal(str(vol)) for ts, vol in (data.get("total_volumes") or [])}
        candles: list[NormalizedCandle] = []
        for point in prices:
            ts_ms, price_val = point[0], point[1]
            price_dec = Decimal(str(price_val))
            ts = datetime.fromtimestamp(int(ts_ms) / 1000, tz=UTC)
            candles.append(
                NormalizedCandle(
                    interval=interval,
                    timestamp=ts,
                    open=price_dec,
                    high=price_dec,
                    low=price_dec,
                    close=price_dec,
                    volume=volumes_by_ts.get(int(ts_ms)),
                )
            )
        candles.sort(key=lambda c: c.timestamp)
        return candles[-limit:] if limit > 0 else candles
