from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class FundingSnapshot:
    asset: str
    exchange: str
    ticker: str
    price: Decimal
    funding_rate: Decimal
    funding_interval: str


@dataclass(frozen=True)
class FundingResult:
    asset: str
    exchange: str
    ticker: str
    snapshot: FundingSnapshot | None = None
    error: str | None = None
