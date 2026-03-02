from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.keyboards.callbacks import MainMenuCb


def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main menu keyboard."""
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Добавить карту", callback_data=MainMenuCb(action="add"))
    builder.button(text="🗂 Мои карты", callback_data=MainMenuCb(action="list"))
    builder.adjust(1)
    return builder.as_markup()
