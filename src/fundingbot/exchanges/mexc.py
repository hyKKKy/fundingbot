from __future__ import annotations

import asyncio
import logging
from decimal import Decimal

from aiohttp import ClientSession

from fundingbot.exchanges.base import ExchangeClient
from fundingbot.models import FundingSnapshot


logger = logging.getLogger(__name__)


class MexcExchangeClient(ExchangeClient):
    name = "MEXC"
    base_url = "https://contract.mexc.com"
    funding_interval = "8h"

    def __init__(self, session: ClientSession) -> None:
        self._session = session

    async def fetch_snapshot(self, asset: str, symbol: str) -> FundingSnapshot:
        last_error: Exception | None = None

        for attempt in range(1, 4):
            try:
                logger.info("Requesting MEXC ticker for symbol=%s attempt=%s", symbol, attempt)
                async with self._session.get(
                    f"{self.base_url}/api/v1/contract/ticker",
                    params={"symbol": symbol},
                ) as response:
                    logger.info("MEXC response status for symbol=%s: %s", symbol, response.status)
                    payload = await response.json()

                data = payload.get("data")
                if not payload.get("success") or not isinstance(data, dict):
                    message = payload.get("message", "unexpected response")
                    raise RuntimeError(f"MEXC API error for {symbol}: {message}")

                return FundingSnapshot(
                    asset=asset,
                    exchange=self.name,
                    ticker=data["symbol"],
                    price=Decimal(str(data["lastPrice"])),
                    funding_rate=Decimal(str(data["fundingRate"])),
                    funding_interval=self.funding_interval,
                )
            except Exception as exc:
                last_error = exc
                logger.warning(
                    "MEXC request failed for symbol=%s attempt=%s: %s",
                    symbol,
                    attempt,
                    exc,
                )
                if attempt < 3:
                    await asyncio.sleep(0.5 * attempt)

        raise RuntimeError(f"MEXC request failed for {symbol}: {last_error}") from last_error
