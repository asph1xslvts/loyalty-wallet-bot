from aiogram.filters.callback_data import CallbackData


class MainMenuCb(CallbackData, prefix="menu"):
    action: str


class CardActionCb(CallbackData, prefix="card"):
    action: str
    card_id: int
