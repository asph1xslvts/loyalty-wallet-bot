from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.db.database import Card
from bot.keyboards.callbacks import CardActionCb, MainMenuCb


def cards_list_keyboard(cards: list[Card]) -> InlineKeyboardMarkup:
    """Keyboard with user cards (supports multiple cards per store)."""
    builder = InlineKeyboardBuilder()

    for card in cards:
        label = f"{card.store} · #{card.id}"
        builder.button(text=label, callback_data=CardActionCb(action="view", card_id=card.id))

    builder.button(text="⬅️ В меню", callback_data=MainMenuCb(action="home"))
    builder.adjust(1)
    return builder.as_markup()


def delete_card_keyboard(card_id: int) -> InlineKeyboardMarkup:
    """Keyboard to delete a selected card."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🗑 Удалить карту", callback_data=CardActionCb(action="delete", card_id=card_id))
    builder.button(text="🗂 К моим картам", callback_data=MainMenuCb(action="list"))
    builder.adjust(1)
    return builder.as_markup()
