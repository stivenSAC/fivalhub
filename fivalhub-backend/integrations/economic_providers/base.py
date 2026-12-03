from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class NormalizedEconomicObservation:
    period_date: date
    value: Decimal
    publication_date: date | None = None
    revision_date: date | None = None


class BaseEconomicProvider(ABC):
    code: str

    @abstractmethod
    def fetch_observations(
        self,
        *,
        series_code: str,
        country_code: str = "US",
        limit: int = 120,
    ) -> list[NormalizedEconomicObservation]:
        raise NotImplementedError
