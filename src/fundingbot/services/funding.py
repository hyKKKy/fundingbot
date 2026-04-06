from __future__ import annotations

import asyncio
import logging

from fundingbot.catalog import DEFAULT_WATCHLIST, TOKEN_CATALOG
from fundingbot.exchanges.base import ExchangeClient
from fundingbot.models import FundingResult


logger = logging.getLogger(__name__)


def _format_error(exc: Exception) -> str:
    message = str(exc).strip() or exc.__class__.__name__
    if len(message) > 80:
        return message[:77] + "..."
    return message


class FundingService:
    def __init__(self, exchanges: dict[str, ExchangeClient]) -> None:
        self._exchanges = exchanges

    async def fetch_token(self, token: str) -> list[FundingResult]:
        exchange_symbols = TOKEN_CATALOG.get(token.upper())
        if exchange_symbols is None:
            raise ValueError(f"Token {token} is not configured.")

        logger.info("Fetching funding data for token=%s across %s exchange(s)", token.upper(), len(exchange_symbols))

        ordered_pairs: list[tuple[str, str, str, str]] = []
        results: list[FundingResult] = []

        for exchange_key, symbol in exchange_symbols.items():
            client = self._exchanges[exchange_key]
            ordered_pairs.append((token.upper(), exchange_key, client.name, symbol))
        for index, (asset, exchange_key, exchange_name, symbol) in enumerate(ordered_pairs, start=1):
            try:
                snapshot = await self._exchanges[exchange_key].fetch_snapshot(token.upper(), symbol)
            except Exception as exc:
                logger.exception(
                    "Exchange fetch failed for exchange=%s symbol=%s",
                    exchange_name,
                    symbol,
                    exc_info=exc,
                )
                results.append(
                    FundingResult(
                        asset=asset,
                        exchange=exchange_name,
                        ticker=symbol,
                        error=_format_error(exc),
                    )
                )
            else:
                results.append(
                    FundingResult(
                        asset=asset,
                        exchange=exchange_name,
                        ticker=symbol,
                        snapshot=snapshot,
                    )
                )
            if index < len(ordered_pairs):
                await asyncio.sleep(0.35)

        logger.info("Funding fetch complete for token=%s", token.upper())
        return results

    async def fetch_watchlist(self, tokens: list[str] | None = None) -> list[FundingResult]:
        selected_tokens = tokens or DEFAULT_WATCHLIST
        logger.info("Fetching funding watchlist for %s token(s)", len(selected_tokens))

        results: list[FundingResult] = []
        for index, token in enumerate(selected_tokens, start=1):
            try:
                batch = await self.fetch_token(token)
            except Exception as exc:
                logger.exception("Funding watchlist fetch failed for token=%s", token, exc_info=exc)
                exchange_symbols = TOKEN_CATALOG.get(token.upper(), {})
                for exchange_key, symbol in exchange_symbols.items():
                    exchange_name = self._exchanges[exchange_key].name
                    results.append(
                        FundingResult(
                            asset=token.upper(),
                            exchange=exchange_name,
                            ticker=symbol,
                            error=_format_error(exc),
                        )
                    )
            else:
                results.extend(batch)

            if index < len(selected_tokens):
                await asyncio.sleep(0.5)

        return results
