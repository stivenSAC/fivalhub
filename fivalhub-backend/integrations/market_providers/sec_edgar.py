import os
from dataclasses import dataclass
from decimal import Decimal

import httpx

from integrations.market_providers.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderUnavailableError,
)


@dataclass(frozen=True)
class NormalizedFundamentals:
    cik: str
    entity_name: str
    currency: str
    form_type: str | None = None
    period_end: str | None = None
    revenue: Decimal | None = None
    net_income: Decimal | None = None
    eps_diluted: Decimal | None = None
    total_assets: Decimal | None = None
    total_liabilities: Decimal | None = None
    stockholders_equity: Decimal | None = None
    shares_outstanding: Decimal | None = None


def _extract_latest_fact(
    us_gaap: dict,
    tags: list[str],
    unit_key: str = "USD",
) -> tuple[Decimal | None, str | None, str | None]:
    for tag in tags:
        concept = us_gaap.get(tag)
        if not concept:
            continue
        units = concept.get("units", {}).get(unit_key)
        if not units:
            continue
        annual_or_q = [
            entry
            for entry in units
            if entry.get("form") in {"10-K", "10-Q"} and entry.get("val") is not None
        ]
        if not annual_or_q:
            continue
        annual_or_q.sort(key=lambda e: (e.get("end") or "", e.get("filed") or ""))
        latest = annual_or_q[-1]
        return (
            Decimal(str(latest["val"])),
            latest.get("end"),
            latest.get("form"),
        )
    return None, None, None


class SECEdgarProvider:
    code = "sec_edgar"
    base_url = "https://data.sec.gov/api/xbrl/companyfacts"

    def __init__(self, user_agent: str | None = None, client: httpx.Client | None = None):
        self.user_agent = user_agent or os.environ.get(
            "SEC_EDGAR_USER_AGENT",
            "FivalHub/0.1 (contact@fivalhub.com)",
        )
        self._client = client

    def fetch_fundamentals(self, cik: str) -> NormalizedFundamentals:
        padded_cik = str(cik).strip().zfill(10)
        url = f"{self.base_url}/CIK{padded_cik}.json"
        headers = {"User-Agent": self.user_agent, "Accept": "application/json"}

        try:
            if self._client is not None:
                response = self._client.get(url, headers=headers, timeout=15.0)
            else:
                with httpx.Client(timeout=15.0) as client:
                    response = client.get(url, headers=headers)
        except httpx.HTTPError as exc:
            raise ProviderUnavailableError(f"SEC EDGAR network error: {exc}") from exc

        if response.status_code == 429:
            raise ProviderRateLimitError("SEC EDGAR rate limit reached (429).")
        if response.status_code >= 500:
            raise ProviderUnavailableError(f"SEC EDGAR server error ({response.status_code}).")
        if response.status_code != 200:
            raise ProviderError(f"SEC EDGAR unexpected status {response.status_code}.")

        data = response.json()
        us_gaap = data.get("facts", {}).get("us-gaap", {})
        if not us_gaap:
            raise ProviderError(f"SEC EDGAR returned no US-GAAP facts for CIK {padded_cik}.")

        revenue, rev_end, rev_form = _extract_latest_fact(
            us_gaap,
            ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"],
            "USD",
        )
        net_income, ni_end, ni_form = _extract_latest_fact(us_gaap, ["NetIncomeLoss"], "USD")
        eps_diluted, _, _ = _extract_latest_fact(
            us_gaap,
            ["EarningsPerShareDiluted"],
            "USD/shares",
        )
        total_assets, _, _ = _extract_latest_fact(us_gaap, ["Assets"], "USD")
        total_liabilities, _, _ = _extract_latest_fact(us_gaap, ["Liabilities"], "USD")
        equity, _, _ = _extract_latest_fact(us_gaap, ["StockholdersEquity"], "USD")
        shares, _, _ = _extract_latest_fact(
            us_gaap,
            ["CommonStockSharesOutstanding"],
            "shares",
        )

        return NormalizedFundamentals(
            cik=padded_cik,
            entity_name=data.get("entityName", ""),
            currency="USD",
            form_type=rev_form or ni_form,
            period_end=rev_end or ni_end,
            revenue=revenue,
            net_income=net_income,
            eps_diluted=eps_diluted,
            total_assets=total_assets,
            total_liabilities=total_liabilities,
            stockholders_equity=equity,
            shares_outstanding=shares,
        )
