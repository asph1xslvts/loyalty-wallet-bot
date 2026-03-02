from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from bot.keyboards.main_menu import main_menu_keyboard


def get_start_router() -> Router:
    """Create router for /start handler."""
    router = Router(name="start")

    @router.message(CommandStart())
    async def cmd_start(message: Message) -> None:
        await message.answer(
            text="Добро пожаловать в кошелёк карт лояльности.\nВыберите действие:",
            reply_markup=main_menu_keyboard(),
        )

    @router.message(Command("menu"))
    async def cmd_menu(message: Message) -> None:
        await message.answer(
            text="Главное меню:",
            reply_markup=main_menu_keyboard(),
        )

    return router
