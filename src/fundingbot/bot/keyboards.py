from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


STOCKS_BUTTON_TEXT = "Get stock funding"


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=STOCKS_BUTTON_TEXT)]],
        resize_keyboard=True,
    )
