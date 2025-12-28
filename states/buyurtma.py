from aiogram.fsm.state import StatesGroup, State

class PersonalData(StatesGroup):
    # Foydalanuvchi buyerda pasdagi holatdan o'tishi kerak
    buyurtma = State()
    order_count=State()
    order_show=State()# ism
    phoneNum = State() # Tel raqami
    email = State()  # email
    location = State()  # lokatsiya






