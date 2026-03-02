from aiogram import Router

from bot.db.database import Database
from bot.handlers.add_card import get_add_card_router
from bot.handlers.my_cards import get_my_cards_router
from bot.handlers.start import get_start_router


def get_root_router(db: Database) -> Router:
    """Build and return the application root router."""
    router = Router()
    router.include_router(get_start_router())
    router.include_router(get_add_card_router(db))
    router.include_router(get_my_cards_router(db))
    return router
