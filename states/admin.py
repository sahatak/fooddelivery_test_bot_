from aiogram.fsm.state import StatesGroup, State


class AdminOrderIdState(StatesGroup):
    waiting_for_id = State()


class AdminClearOrdersState(StatesGroup):
    confirm = State()


class AdminDeleteProductState(StatesGroup):
    waiting_for_product_id = State()
    waiting_for_confirm = State()



class AdminProductStates(StatesGroup):
    waiting_name = State()
    waiting_price = State()
    waiting_measurement = State()
    waiting_type = State()
    waiting_under_type = State()
    waiting_photo_product_id= State()
    waiting_photo_url = State()
    waiting_photo_file= State()
    waiting_photo = State()



class AdminTurnState(StatesGroup):
    waiting = State()

class UserOrderState(StatesGroup):
    waiting_for_id = State()
class AdminReviewState(StatesGroup):
    waiting_review_id = State()
class AdminInvoiceControlState(StatesGroup):
    waiting_order_status = State()
    waiting_payment_status = State()
    waiting_delivering_status = State()
class AdminClearOrderState(StatesGroup):
    confirm_1 = State()
    confirm_2 = State()