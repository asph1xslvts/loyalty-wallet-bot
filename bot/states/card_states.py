from aiogram.fsm.state import State, StatesGroup


class AddCardState(StatesGroup):
    """FSM states for the add-card flow."""

    waiting_for_custom_store = State()
    waiting_for_photo = State()
