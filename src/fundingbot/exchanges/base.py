from __future__ import annotations

from abc import ABC, abstractmethod

from fundingbot.models import FundingSnapshot


class ExchangeClient(ABC):
    name: str

    @abstractmethod
    async def fetch_snapshot(self, asset: str, symbol: str) -> FundingSnapshot:
        raise NotImplementedError
