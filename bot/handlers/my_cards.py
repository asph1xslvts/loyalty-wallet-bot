import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.db.database import Database
from bot.keyboards.callbacks import CardActionCb, MainMenuCb
from bot.keyboards.card_keyboards import cards_list_keyboard, delete_card_keyboard
from bot.keyboards.main_menu import main_menu_keyboard

logger = logging.getLogger(__name__)


def get_my_cards_router(db: Database) -> Router:
    """Create router for listing/viewing/deleting user cards."""
    router = Router(name="my_cards")

    @router.callback_query(MainMenuCb.filter(F.action == "home"))
    async def open_home_menu(callback: CallbackQuery) -> None:
        if callback.message.text:
            await callback.message.edit_text(
                text="Главное меню:",
                reply_markup=main_menu_keyboard(),
            )
        else:
            await callback.message.answer(
                text="Главное меню:",
                reply_markup=main_menu_keyboard(),
            )
        await callback.answer()

    @router.callback_query(MainMenuCb.filter(F.action == "list"))
    async def show_cards(callback: CallbackQuery) -> None:
        try:
            cards = await db.get_user_cards(user_id=callback.from_user.id)
        except Exception:
            logger.exception("Failed to get cards for user=%s", callback.from_user.id)
            await callback.answer("Не удалось загрузить карты", show_alert=True)
            return

        if not cards:
            if callback.message.text:
                await callback.message.edit_text(
                    "У вас пока нет сохранённых карт.",
                    reply_markup=main_menu_keyboard(),
                )
            else:
                await callback.message.answer(
                    "У вас пока нет сохранённых карт.",
                    reply_markup=main_menu_keyboard(),
                )
            await callback.answer()
            return

        if callback.message.text:
            await callback.message.edit_text(
                text="Ваши карты:",
                reply_markup=cards_list_keyboard(cards),
            )
        else:
            await callback.message.answer(
                text="Ваши карты:",
                reply_markup=cards_list_keyboard(cards),
            )
        await callback.answer()

    @router.message(Command("cards"))
    async def show_cards_command(message: Message) -> None:
        try:
            cards = await db.get_user_cards(user_id=message.from_user.id)
        except Exception:
            logger.exception("Failed to get cards for user=%s", message.from_user.id)
            await message.answer("Не удалось загрузить карты")
            return

        if not cards:
            await message.answer(
                "У вас пока нет сохранённых карт.",
                reply_markup=main_menu_keyboard(),
            )
            return

        await message.answer(
            text="Ваши карты:",
            reply_markup=cards_list_keyboard(cards),
        )

    @router.callback_query(CardActionCb.filter(F.action == "view"))
    async def view_card(callback: CallbackQuery, callback_data: CardActionCb) -> None:
        try:
            card = await db.get_user_card(
                card_id=callback_data.card_id,
                user_id=callback.from_user.id,
            )
        except Exception:
            logger.exception(
                "Failed to get card id=%s for user=%s",
                callback_data.card_id,
                callback.from_user.id,
            )
            await callback.answer("Не удалось открыть карту", show_alert=True)
            return

        if card is None:
            await callback.answer("Карта не найдена", show_alert=True)
            return

        await callback.message.answer_photo(
            photo=card.file_id,
            caption=f"{card.store}\nДобавлена: {card.created_at}",
            reply_markup=delete_card_keyboard(card.id),
        )
        await callback.answer()

    @router.callback_query(CardActionCb.filter(F.action == "delete"))
    async def delete_card(callback: CallbackQuery, callback_data: CardActionCb) -> None:
        try:
            deleted = await db.delete_user_card(
                card_id=callback_data.card_id,
                user_id=callback.from_user.id,
            )
        except Exception:
            logger.exception(
                "Failed to delete card id=%s for user=%s",
                callback_data.card_id,
                callback.from_user.id,
            )
            await callback.answer("Не удалось удалить карту", show_alert=True)
            return

        if not deleted:
            await callback.answer("Карта не найдена", show_alert=True)
            return

        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.answer("Карта удалена")

    return router
