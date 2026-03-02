import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.db.database import Database
from bot.keyboards.callbacks import MainMenuCb
from bot.keyboards.main_menu import main_menu_keyboard
from bot.states.card_states import AddCardState

logger = logging.getLogger(__name__)


def get_add_card_router(db: Database) -> Router:
    """Create router for add-card FSM flow."""
    router = Router(name="add_card")

    @router.callback_query(MainMenuCb.filter(F.action == "add"))
    async def start_add_card(callback: CallbackQuery, state: FSMContext) -> None:
        await state.clear()
        await state.set_state(AddCardState.waiting_for_custom_store)
        await callback.message.edit_text(
            text="Введите название магазина или своей категории текстом:",
        )
        await callback.answer()

    @router.message(Command("add"))
    async def start_add_card_command(message: Message, state: FSMContext) -> None:
        await state.clear()
        await state.set_state(AddCardState.waiting_for_custom_store)
        await message.answer("Введите название магазина или своей категории текстом:")

    @router.message(AddCardState.waiting_for_custom_store)
    async def receive_custom_store(message: Message, state: FSMContext) -> None:
        if not message.text or not message.text.strip():
            await message.answer("Название не может быть пустым. Введите текстом название магазина/категории.")
            return

        store = message.text.strip()
        await state.update_data(store=store)
        await state.set_state(AddCardState.waiting_for_photo)
        await message.answer(f"Категория: {store}\nТеперь отправьте фото штрихкода или QR.")

    @router.message(AddCardState.waiting_for_photo, F.photo)
    async def receive_card_photo(message: Message, state: FSMContext) -> None:
        user_data = await state.get_data()
        store = user_data.get("store")

        if not isinstance(store, str) or not store:
            await state.clear()
            await message.answer(
                "Категория не выбрана. Начните заново через меню.",
                reply_markup=main_menu_keyboard(),
            )
            return

        photo = message.photo[-1]
        file_id = photo.file_id

        try:
            await db.add_card(user_id=message.from_user.id, store=store, file_id=file_id)
        except Exception:
            logger.exception("Failed to save card for user=%s", message.from_user.id)
            await message.answer("Не удалось сохранить карту. Попробуйте ещё раз.")
            return

        await state.clear()
        await message.answer("Карта успешно сохранена.", reply_markup=main_menu_keyboard())

    @router.message(AddCardState.waiting_for_photo)
    async def receive_non_photo(message: Message) -> None:
        await message.answer("Пожалуйста, отправьте фото со штрихкодом или QR.")

    return router
