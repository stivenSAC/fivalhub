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

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

INTERVAL_TO_YAHOO = {
    "1m": ("1d", "1m"),
    "1h": ("5d", "1h"),
    "1d": ("1y", "1d"),
    "1wk": ("5y", "1wk"),
}


@dataclass(frozen=True)
class DiscoveredSymbol:
    symbol: str
    name: str
    quote_type: str
    exchange: str


def _to_decimal(value) -> Decimal | None:
    if value is None:
        return None
    try:
        dec = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None
    if dec.is_nan() or dec.is_infinite():
        return None
    return dec


class YahooFinanceProvider(BaseMarketProvider):
    """Zero-API-key market adapter for stocks, ETFs, global indices, commodities, REITs, bonds, and FX."""

    code = "yahoo_finance"
    base_url = "https://query1.finance.yahoo.com"

    def __init__(self, client: httpx.Client | None = None, timeout: float = 12.0):
        self._client = client
        self.timeout = timeout

    def _get(self, path: str, params: dict) -> dict:
        headers = {"User-Agent": DEFAULT_USER_AGENT, "Accept": "application/json"}
        url = f"{self.base_url}{path}"
        try:
            if self._client is not None:
                response = self._client.get(url, params=params, headers=headers, timeout=self.timeout)
            else:
                with httpx.Client(timeout=self.timeout, follow_redirects=True) as client:
                    response = client.get(url, params=params, headers=headers)
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"Yahoo Finance network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("Yahoo Finance rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"Yahoo Finance server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"Yahoo Finance unexpected status {response.status_code}.")

        try:
            return response.json()
        except ValueError as exc:
            raise ProviderError(f"Yahoo Finance invalid JSON: {exc}") from exc

    def fetch_quote_and_history(
        self,
        symbol: str,
        *,
        interval: str = "1d",
        range_override: str | None = None,
        limit: int = 365,
    ) -> tuple[NormalizedQuote, list[NormalizedCandle]]:
        default_range, y_interval = INTERVAL_TO_YAHOO.get(interval, ("1y", "1d"))
        y_range = range_override or default_range
        payload = self._get(
            f"/v8/finance/chart/{symbol}",
            {"range": y_range, "interval": y_interval, "includePrePost": "false"},
        )

        chart = payload.get("chart") or {}
        if chart.get("error"):
            raise ProviderError(f"Yahoo Finance error for {symbol}: {chart['error']}")
        results = chart.get("result") or []
        if not results:
            raise ProviderError(f"Yahoo Finance returned empty result for {symbol}.")

        res = results[0]
        meta = res.get("meta") or {}
        timestamps = res.get("timestamp") or []
        quote_block = ((res.get("indicators") or {}).get("quote") or [{}])[0] or {}
        adj_block = ((res.get("indicators") or {}).get("adjclose") or [{}])[0] or {}

        opens = quote_block.get("open") or []
        highs = quote_block.get("high") or []
        lows = quote_block.get("low") or []
        closes = quote_block.get("close") or []
        volumes = quote_block.get("volume") or []
        adjcloses = adj_block.get("adjclose") or []

        candles: list[NormalizedCandle] = []
        for idx, ts_raw in enumerate(timestamps):
            close_v = _to_decimal(closes[idx] if idx < len(closes) else None)
            if close_v is None or close_v <= Decimal("0"):
                continue
            open_v = _to_decimal(opens[idx] if idx < len(opens) else None) or close_v
            high_v = _to_decimal(highs[idx] if idx < len(highs) else None) or max(open_v, close_v)
            low_v = _to_decimal(lows[idx] if idx < len(lows) else None) or min(open_v, close_v)
            if low_v > high_v:
                low_v, high_v = min(open_v, close_v), max(open_v, close_v)
            vol_v = _to_decimal(volumes[idx] if idx < len(volumes) else None)
            if vol_v is not None and vol_v < Decimal("0"):
                vol_v = None
            adj_v = _to_decimal(adjcloses[idx] if idx < len(adjcloses) else None)
            ts = datetime.fromtimestamp(int(ts_raw), tz=UTC)
            candles.append(
                NormalizedCandle(
                    interval=interval,
                    timestamp=ts,
                    open=open_v,
                    high=high_v,
                    low=low_v,
                    close=close_v,
                    adjusted_close=adj_v,
                    volume=vol_v,
                )
            )

        candles.sort(key=lambda c: c.timestamp)
        if limit > 0:
            candles = candles[-limit:]

        price = _to_decimal(meta.get("regularMarketPrice"))
        if price is None and candles:
            price = candles[-1].close
        if price is None or price <= Decimal("0"):
            raise ProviderError(f"Yahoo Finance returned no valid price for {symbol}.")

        prev_close = _to_decimal(meta.get("previousClose"))
        if prev_close is None:
            if len(candles) >= 2:
                prev_close = candles[-2].close
            else:
                prev_close = _to_decimal(meta.get("chartPreviousClose"))

        change: Decimal | None = None
        change_pct: Decimal | None = None
        if prev_close is not None and prev_close > Decimal("0"):
            change = (price - prev_close).quantize(Decimal("0.00000001"))
            change_pct = ((change / prev_close) * Decimal("100")).quantize(Decimal("0.0001"))

        market_time_raw = meta.get("regularMarketTime")
        market_ts = (
            datetime.fromtimestamp(int(market_time_raw), tz=UTC)
            if market_time_raw
            else (candles[-1].timestamp if candles else datetime.now(tz=UTC))
        )
        currency = (meta.get("currency") or "USD").upper()[:3]
        vol_meta = _to_decimal(meta.get("regularMarketVolume"))
        if vol_meta is None and candles:
            vol_meta = candles[-1].volume

        quote = NormalizedQuote(
            price=price,
            currency=currency,
            change=change,
            change_percent=change_pct,
            volume=vol_meta,
            market_timestamp=market_ts,
            data_status="DELAYED",
        )
        return quote, candles

    def fetch_quote(self, symbol: str) -> NormalizedQuote:
        quote, _ = self.fetch_quote_and_history(
            symbol,
            interval="1d",
            range_override="5d",
            limit=5,
        )
        return quote

    def fetch_history(
        self,
        symbol: str,
        interval: str = "1d",
        limit: int = 365,
    ) -> list[NormalizedCandle]:
        _, candles = self.fetch_quote_and_history(symbol, interval=interval, limit=limit)
        return candles

    def search_symbols(self, query: str, limit: int = 8) -> list[DiscoveredSymbol]:
        if not query or not query.strip():
            return []
        payload = self._get(
            "/v1/finance/search",
            {"q": query.strip(), "quotesCount": str(limit), "newsCount": "0"},
        )
        results: list[DiscoveredSymbol] = []
        for item in payload.get("quotes") or []:
            sym = (item.get("symbol") or "").strip()
            name = (item.get("longname") or item.get("shortname") or sym).strip()
            qtype = (item.get("quoteType") or "").upper()
            exch = (item.get("exchange") or "").upper()
            if sym and qtype in {"EQUITY", "ETF", "INDEX", "CRYPTOCURRENCY", "FUTURE", "CURRENCY", "MUTUALFUND"}:
                results.append(
                    DiscoveredSymbol(
                        symbol=sym,
                        name=name[:200],
                        quote_type=qtype,
                        exchange=exch,
                    )
                )
        return results[:limit]
