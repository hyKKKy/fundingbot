from __future__ import annotations

from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardRemove

from fundingbot.bot.keyboards import STOCKS_BUTTON_TEXT, main_keyboard
from fundingbot.formatters import format_funding_tables
from fundingbot.services.funding import FundingService


def create_router(funding_service: FundingService) -> Router:
    router = Router()
    active_chats: set[int] = set()

    @router.message(CommandStart())
    async def handle_start(message: Message) -> None:
        await message.answer(
            "Press the button and I will send stock perpetual prices and funding rates from MEXC and Ourbit.",
            reply_markup=main_keyboard(),
        )

    @router.message(F.text == STOCKS_BUTTON_TEXT)
    async def handle_stocks_button(message: Message) -> None:
        if message.chat is None:
            return

        chat_id = message.chat.id
        if chat_id in active_chats:
            await message.answer(
                "Funding request is already running for this chat. Please wait for the current response.",
                reply_markup=main_keyboard(),
            )
            return

        active_chats.add(chat_id)
        try:
            await message.answer(
                "Loading funding data...",
                reply_markup=ReplyKeyboardRemove(),
            )

            results = await funding_service.fetch_watchlist()
            pages = format_funding_tables(results)

            for index, page in enumerate(pages, start=1):
                await message.answer(
                    page,
                    parse_mode=ParseMode.HTML,
                    reply_markup=main_keyboard() if index == len(pages) else None,
                )
        finally:
            active_chats.discard(chat_id)

    return router
