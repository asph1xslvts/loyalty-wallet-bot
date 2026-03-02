import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, MenuButtonCommands

from bot.config import load_config
from bot.db.database import Database
from bot.handlers import get_root_router


async def setup_bot_menu(bot: Bot) -> None:
    """Configure bot command menu in Telegram client."""
    await bot.set_my_commands(
        commands=[
            BotCommand(command="start", description="Запуск"),
            BotCommand(command="menu", description="Главное меню"),
            BotCommand(command="add", description="Добавить карту"),
            BotCommand(command="cards", description="Мои карты"),
        ]
    )
    await bot.set_chat_menu_button(menu_button=MenuButtonCommands())


async def main() -> None:
    """Application entry point."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    config = load_config()
    db = Database(config.db_path)
    await db.init()

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    await setup_bot_menu(bot)

    dp = Dispatcher()
    dp.include_router(get_root_router(db))

    logging.info("Bot started")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logging.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())
