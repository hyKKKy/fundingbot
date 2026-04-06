from __future__ import annotations

import asyncio
import logging

from aiohttp import ClientSession, ClientTimeout
from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramNetworkError

from fundingbot.bot.handlers import create_router
from fundingbot.config import load_settings
from fundingbot.exchanges.mexc import MexcExchangeClient
from fundingbot.exchanges.ourbit import OurbitExchangeClient
from fundingbot.logging_config import configure_logging
from fundingbot.services.funding import FundingService


logger = logging.getLogger(__name__)


async def main() -> None:
    configure_logging()
    settings = load_settings()
    timeout = ClientTimeout(total=30, connect=10, sock_read=30)

    logger.info("Starting funding bot")

    async with ClientSession(timeout=timeout) as session:
        funding_service = FundingService(
            exchanges={
                "mexc": MexcExchangeClient(session),
                "ourbit": OurbitExchangeClient(session),
            }
        )

        bot = Bot(token=settings.bot_token)
        dispatcher = Dispatcher()
        dispatcher.include_router(create_router(funding_service))

        try:
            logger.info("Checking Telegram bot access with get_me")
            me = await bot.get_me()
            logger.info("Telegram connection OK. Logged in as @%s (id=%s)", me.username, me.id)

            logger.info("Deleting webhook and dropping pending updates")
            await bot.delete_webhook(drop_pending_updates=True)

            logger.info("Polling started. Press Ctrl+C to stop.")
            await dispatcher.start_polling(bot)
        except TelegramNetworkError:
            logger.exception(
                "Telegram network error while starting polling. "
                "Your token looks fine, so this is likely connectivity/firewall/proxy related."
            )
            raise
        finally:
            logger.info("Closing bot session")
            await bot.session.close()


def run() -> None:
    asyncio.run(main())
