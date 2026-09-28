from aiogram.fsm.state import StatesGroup, State


class AddItemState(StatesGroup):
    category = State()
    photo = State()
    name = State()
    description = State()
    price_type = State()
    price = State()
    file = State()
    confirm = State()


class EditItemState(StatesGroup):
    choosing_item = State()
    waiting_value = State()


class ChangePriceState(StatesGroup):
    choosing_item = State()
    waiting_price = State()


class DeleteItemState(StatesGroup):
    category = State()
    choosing_item = State()
    confirm = State()


class PaymentState(StatesGroup):
    waiting_receipt = State()
