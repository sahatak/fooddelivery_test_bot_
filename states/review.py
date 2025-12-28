from aiogram.fsm.state import StatesGroup, State

class MenuReviewsState(StatesGroup):
    menu = State()
    writing_text = State()
    giving_mark = State()
    add_media = State()
    get_media = State()