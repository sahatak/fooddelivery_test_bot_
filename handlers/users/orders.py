from aiogram import Router, F
import logging
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, ReplyKeyboardRemove,LabeledPrice
from aiogram.types import Message
from keyboards.inline.kb_inl_prod import (
    order_bosh_menu,
    order_food_menu,
    get_food_menu,
    order,
    just_pay_check_kb)
#from koji.plugin import callback
from loader import db,bot
from data.config import ADMINS
from utils.db_api.db_all import Database
from states.buyurtma import PersonalData
from keyboards.default.kb_default import (
    bosh_menu,
    order_menu, pak_menu,
    cence_menu,
    bekor_menu,
    yakunlash_kb,
    phone_request_kb)
#from utils.misc.make_invoice import generate_invoice
from keyboards.inline.kb_inl_prod import order_ready_kb, payment_check_kb
from utils.misc.make_invoice import Productes

logger = logging.getLogger(__name__)
router = Router()
order_son=1
#=======================================================================================================================
#   ✅ BUYURTMA
#=======================================================================================================================

@router.message(F.text=="✅ BUYURTMA")
async def bosh_inl_menyu(message: Message, state: FSMContext):
    await message.delete()
    #await db.delete_orders()
    await state.set_state(PersonalData.buyurtma)
    user = message.from_user
    idisi=user.id
    await db.create_table_orders()
    await db.delete_order(idisi)

    # Admin tekshiruvi
    try:
        await message.answer("Buyurtma uchun",reply_markup=pak_menu)
        await message.answer("Buyurtma uchun mahsulot tanlang", reply_markup=order_bosh_menu)
        products = await db.select_all_products()

    except Exception as e:
        logger.error(f"Admin panel error: {e}")
        await message.answer("❌ Xatolik yuz berdi!")

@router.callback_query (F.data=="food_all")
async def kb_menu_f(call:CallbackQuery):

    await call.answer()
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer("Taomlar bolimi\nbo‘limni tanlang:", reply_markup=order_food_menu)

@router.message(F.text=="🔝 Ortga")
async def bosh_inl_menyu(message: Message, state: FSMContext):
    await message.delete()
    await message.answer("Buyurtma uchun mahsulot tanlang", reply_markup=order_bosh_menu)

@router.message(F.text=="📝 Bosh menyu")
async def bosh_inl_menyu(message: Message, state: FSMContext):
    await message.delete()
    await message.answer("Buyurtmanibekor qilmoqchimisiz?", reply_markup=cence_menu)

#=======================================================================================================================
#   ❇️ Buyurtma berish
#=======================================================================================================================
@router.message(F.text=="❇️ Buyurtma berish")
async def bosh_order_list(message: Message):
    await message.delete()
    user = message.from_user
    idisi = user.id
    # order_list = await db.select_all_orders()
    order_list = await db.select_all_order(idisi)
    print('111111111', type(order_list))
    print('>>>>>>>>', order_list)
    try:
        if order_list:

            orderlar = order_list
            n = 1
            cost_summ = 0
            orders_list = ""
            answer_list = f"Mijoz:  {order_list[-1]['user_name']} \n\nvaqti :{order_list[-1]['created_at']}\n\nBuyurtmalar:\n"
            for orderi in orderlar:
                list_text = f"{n} _ {orderi['product_name']} - {orderi['order_cost']} so'm\n"
                n = n + 1
                orders_list += list_text
                cost = orderi['order_cost']
                cost_summ += cost

            answer_list = answer_list + orders_list
            await message.answer(f"{answer_list}\nUmumiy narh: {cost_summ} so'm ",reply_markup=order)
        # return order_pakage = [order_list, answer_list, cost_summ, idisi]
        else:
            await message.answer("Savat bo'sh", reply_markup=order_menu)
    except Exception as e:
        logger.error(f"ERROR: {e}")
#--------------------------
# ❎ Bekor qilish
#--------------------------
@router.callback_query (F.data=="❎_bekor_qilish")
async def kb_menu_f(call:CallbackQuery):
    user = call.from_user
    idisi = user.id
    await db.delete_order(idisi)
    await call.answer("Buyurtma bekor qilish...",cache_time=3)
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer("Taomlar bolimi\nbo‘limni tanlang:", reply_markup=order_bosh_menu)


 # --------------------------
 # ⬅️ Ortga
 # --------------------------
@router.message(F.text == "⬅️ Ortga")
async def go_back(message: Message):
    await message.delete()  # foydalanuvchi xabarini o'chiradi

    # Reply keyboardni o'chirish
    await message.answer("Buyurtmani o'zgartiring", reply_markup=ReplyKeyboardRemove())
    # Yangi menu
    await message.answer("Taomlar :", reply_markup=order_bosh_menu)
    await message.answer("bo‘limi:", reply_markup=order_menu)

#--------------------------
# ⬅️ Orqatga
#--------------------------
@router.callback_query (F.data=="⬅️_ortga")
async def kb_menu_f(call:CallbackQuery):

    await call.answer("Buyurtmani o'zgartiring",cache_time=2)
    await call.message.edit_reply_markup(reply_markup=None)
    await call.message.answer("Taomlar bolimi:", reply_markup=order_bosh_menu)

#--------------------------
# 🔂 Nomer
#--------------------------
@router.message(F.text == "🔂 Nomer")
async def kb_menu_n(message: Message, state: FSMContext):
    print("🔂 Nomer tugmasi bosildi — filtr ishladi!")

    await message.answer(
        "📱 Iltimos telefon raqamingizni yuboring:",
        reply_markup=phone_request_kb
    )

    await state.set_state(PersonalData.phoneNum)


@router.message(PersonalData.phoneNum)
async def get_phone(message: Message, state: FSMContext):
    phone = None

    if message.contact:
        phone = message.contact.phone_number
    elif message.text.isdigit() and len(message.text) == 9:  # faqat 9 raqamli raqam
        s_kod='+998'
        phone =s_kod+message.text
    else:
        return await message.answer("❗️ Faqat kontakt jonating yoki telefon raqam kiriting: misol (987654321)")

    #phone = message.contact.phone_number if message.contact  else message.text

    await db.update_user_phone(message.from_user.id, phone)
    await state.update_data(phone=phone)

    await message.answer(
        "📞 Raqamingiz qabul qilindi!",

    )

    # Saqlangan buyurtma ma'lumotlarini qayta olish
    data = await state.get_data()

    await message.answer(
        f"{data['answer_list']}\nUmumiy narx: {data['cost_summ']} so'm\n{data['phone']}\n\n"
        f"Buyurtmani yakunlash uchun pastdagi tugmalardan foydalaning:",
        reply_markup=yakunlash_kb
    )

    await state.set_state(PersonalData.buyurtma)


#-----------------------------------------------------
# ✅ Buyurtmani tastiqlash (call-back=✅_tastiqlash)
#-----------------------------------------------------
@router.callback_query(F.data == "✅_tastiqlash")
async def tasdiqlash_handler(call: CallbackQuery, state: FSMContext):
    user_id = call.from_user.id

    order_list = await db.select_all_order(user_id)
    if not order_list:
        return await call.answer("Savat bo'sh!", show_alert=True)

    n = 1
    cost_summ = 0
    orders_list = ""
    answer_list = f"Mijoz: {order_list[-1]['user_name']}\nVaqti: {order_list[-1]['created_at']}\n\nBuyurtmalar:\n"
    for order in order_list:
        line = f"{n}. {order['product_name']} - {order['order_cost']} so'm\n"
        orders_list += line
        cost_summ += order['order_cost']
        n += 1
    answer_list += orders_list

    await db.create_table_order_pak()
    await db.create_table_invoice()

    user_data = await db.get_user(telegram_id=user_id)
    phone = user_data['phone'] if user_data else None

    # FSM ga saqlaymiz
    await state.update_data(answer_list=answer_list, cost_summ=cost_summ, phone=phone)

    if not phone:
        await call.message.answer("📱 Iltimos telefon raqamingizni yuboring:", reply_markup=phone_request_kb)
        await state.set_state(PersonalData.phoneNum)
    else:
        data = await state.get_data()
        await call.message.answer(
            f"{answer_list}\nUmumiy narx: {cost_summ} so'm\nTelefon: {data['phone']}\n\nBuyurtmani yakunlash uchun pastdagi tugmani bosing:",
            reply_markup=yakunlash_kb
        )
        await state.set_state(PersonalData.buyurtma)

    @router.message(PersonalData.phoneNum)
    async def get_phone(message: Message, state: FSMContext):
        phone = message.contact.phone_number if message.contact else message.text
        await db.update_user_phone(message.from_user.id, phone)
        await state.update_data(phone=phone)

        data = await state.get_data()
        await message.answer(
            f"{data['answer_list']}\nUmumiy narx: {data['cost_summ']} so'm\n{data['phone']}\n\nBuyurtmani yakunlash tugmasini bosing:",
            reply_markup=yakunlash_kb
        )
        await state.set_state(PersonalData.buyurtma)

# ==============================
# 📦 O'zim tolayman
# ===========================================

@router.message(F.text == "📦 O'zim tolayman")
async def finish_order(message: Message, state: FSMContext):
        await message.delete()
        position = False
        late_payments = []
        try:
            data = await state.get_data()
            user_id = message.from_user.id
            user_name = message.from_user.full_name

            result = await db.add_order_pac(
                user_name=user_name,
                telegram_id=user_id,
                in_pak=data['answer_list'],
                total_cost=data['cost_summ'],
                phone=data['phone'],
                location=None
            )

            if not result:
                await message.answer("❌ Buyurtma saqlanmadi")
                return
            order_pak = result

            await db.add_invoice(
                order_id=order_pak['order_pak_id'],
                user_id=order_pak['telegram_id'],
                phone=order_pak['phone'],
                user_name=order_pak['user_name'],
                total_cost=order_pak['total_cost'],
                courier_tip=0,
                order_status="not_ready",
                payment_method="self_payment",
                payment_status="not_ready_for_payment",
                delivery_status="not_ready_for_deliver", )
            # delivered_at=None,

            invoice = await db.get_invoice(result['order_pak_id'])
            await message.answer(
                "✅ Buyurtmangiz qabul qilindi.\n"
                "💰 To‘lovni o‘zingiz amalga oshirasiz."
                f"Iltimos aloqa qilishimiz uchun \n"
                f"{invoice[0]['phone']} nomeringizni ishlab turishini taminlan",
                reply_markup=bosh_menu
            )
            invoice = await db.get_invoice(result['order_pak_id'])
            order_pak_id = result['order_pak_id']
            ADMIN_PHONE = "+998930026113"
            ADMIN_ID = ADMINS[0]
            await message.answer(

                f"{data['answer_list']}\nUmumiy narx: {data['cost_summ']} so'm\n"
                f"Buyurtma raqami: {order_pak_id}\n"
                f"To'lov turi: {invoice[0]['payment_method']}\n"
                f"To'lov holati :  {invoice[0]['payment_status']}\n"

                f"Admin raqami: {ADMIN_PHONE}", reply_markup=bosh_menu)

            await message.bot.send_message(
                ADMIN_ID,
                f"🆕 Yangi buyurtma!\n\n"
                f"{data['answer_list']}\n"
                f"Umumiy narx: {data['cost_summ']} so'm\n"
                f"Buyurtma ID: {order_pak_id}\n"
                f"To'lov turi: {invoice[0]['payment_method']}\n"
                f"To'lov holati :  {invoice[0]['payment_status']}\n"
                f"User: {user_name}\n"
                f"Telefon: {data['phone']}"

            )
            await db.delete_order(user_id)
            await state.clear()

        except Exception as e:
            await message.answer("⚠️ Xatolik yuz berdi, qayta urinib ko‘ring")
            print("FINISH_ORDER ERROR:", str(e), e)


#=======================================
# 🛵 Kuryer orqali
#=======================================

@router.message(F.text == "🛵 Kuryer orqali")
async def finish_order(message: Message, state: FSMContext):
    await message.delete()
    position = False
    late_payments = []
    try:
        data = await state.get_data()
        user_id = message.from_user.id
        user_name = message.from_user.full_name

        result = await db.add_order_pac(
            user_name=user_name,
            telegram_id=user_id,
            in_pak=data['answer_list'],
            total_cost=data['cost_summ'],
            phone=data['phone'],
            location=None              )

        if not result:
            await message.answer("❌ Buyurtma saqlanmadi")
            return
        order_pak = result

        await db.add_invoice(
            order_id=order_pak['order_pak_id'],
            user_id=order_pak['telegram_id'],
            phone=order_pak['phone'],
            user_name=order_pak['user_name'],
            total_cost=order_pak['total_cost'],
            courier_tip=0,
            order_status="not_ready",
            payment_method="by_courier",
            payment_status="not_ready_for_payment",
            delivery_status="not_ready_for_deliver", )
            # delivered_at=None,
        invoice=await db.get_invoice(result['order_pak_id'])
        await message.answer(
                    f"✅ Buyurtmangiz qabul qilindi.\n"
                    f"💰 To‘lovni kuryer orqali amalga oshirasiz.\n"
                    f"Iltimos kuryer bilan aloqa qilish uchun \n"
                    f"{invoice[0]['phone']} nomeringizni ishlab turishini taminlan",
                    reply_markup=bosh_menu
                )
        invoice = await db.get_invoice(result['order_pak_id'])
        order_pak_id = result['order_pak_id']
        ADMIN_PHONE = "+998930026113"
        ADMIN_ID = ADMINS[0]
        await message.answer(

                    f"{data['answer_list']}\nUmumiy narx: {data['cost_summ']} so'm\n"
                    f"Buyurtma raqami: {order_pak_id}\n"
                    f"To'lov turi: {invoice[0]['payment_method']}\n"
                    f"To'lov holati :  {invoice[0]['payment_status']}\n"

                    f"Admin raqami: {ADMIN_PHONE}", reply_markup=bosh_menu)

        await message.bot.send_message(
                    ADMIN_ID,
                    f"🆕 Yangi buyurtma!\n\n"
                    f"{data['answer_list']}\n"
                    f"Umumiy narx: {data['cost_summ']} so'm\n"
                    f"Buyurtma ID: {order_pak_id}\n"
                    f"To'lov turi: {invoice[0]['payment_method']}\n"
                    f"To'lov holati :  {invoice[0]['payment_status']}\n"
                    f"User: {user_name}\n"
                    f"Telefon: {data['phone']}"

                )
        await db.delete_order(user_id)
        await state.clear()

    except Exception as e:
        await message.answer("⚠️ Xatolik yuz berdi, qayta urinib ko‘ring")
        print("FINISH_ORDER ERROR:", str(e), e)







#=======================================
# 💳 Click all (product+delivery) and 💳 Click ( just product)
#=======================================

@router.message(F.text == "💳 Click all (product+delivery)")
async def finish_order(message: Message, state: FSMContext):
    await message.delete()

    try:
        data = await state.get_data()
        user_id = message.from_user.id
        user_name = message.from_user.full_name

        # 1️⃣ Order saqlaymiz
        order_pak = await db.add_order_pac(
            user_name=user_name,
            telegram_id=user_id,
            in_pak=data['answer_list'],
            total_cost=data['cost_summ'],
            phone=data['phone'],
            location=None
        )

        if not order_pak:
            return await message.answer("❌ Buyurtma saqlanmadi")

        order_id = order_pak['order_pak_id']

        # 2️⃣ Invoice yaratamiz (CLICK)
        await db.add_invoice(
            order_id=order_id,
            user_id=user_id,
            phone=data['phone'],
            user_name=user_name,
            total_cost=data['cost_summ'],
            courier_tip=0,
            order_status="not_ready",
            payment_method="click_all",
            payment_status="waiting_payment",
            delivery_status="not_ready_for_deliver"
        )

        # 3️⃣ CLICK INVOICE YUBORAMIZ
        product = Productes(
            title="Buyurtma to‘lovi",
            description=f"Buyurtma #{order_id}",
            payload=f"ORDER_{order_id}",
            currency="UZS",
            prices=[
                LabeledPrice(
                    label="Jami summa",
                    amount=data['cost_summ'] * 100
                )
            ],
            start_parameter="create_invoice",
            need_phone_number=False
        )

        await message.bot.send_invoice(
            chat_id=message.chat.id,
            **product.generate_invoice()
        )

        # 4️⃣ ADMIN GA XABAR
        ADMIN_ID = ADMINS[0]

        await message.bot.send_message(
            ADMIN_ID,
            f"🆕 Yangi CLICK buyurtma!\n\n"
            f"{data['answer_list']}\n"
            f"💰 Summa: {data['cost_summ']} so'm\n"
            f"🆔 Buyurtma ID: {order_id}\n"
            f"💳 To‘lov turi: Click (all)\n"
            f"👤 User: {user_name}\n"
            f"📞 Tel: {data['phone']}"
        )

        await state.clear()

    except Exception as e:
        print("FINISH_ORDER ERROR:", e)
        await message.answer("⚠️ Xatolik yuz berdi, qayta urinib ko‘ring")

@router.message(F.successful_payment)
async def payment_success(message: Message):
    payload = message.successful_payment.invoice_payload
    order_id = int(payload.replace("ORDER_", ""))

    await db.execute(
        "UPDATE Invoice SET payment_status='paid' WHERE order_id=%s",
        (order_id,),
        execute=True
    )

    await message.answer(
        f"✅ Buyurtma #{order_id} uchun to‘lov muvaffaqiyatli amalga oshirildi!",
        reply_markup=bosh_menu   # 👈 TO‘G‘RI JOYI
    )

#=======================================================================================================================
# ORDER TABLESI YARATILDI
#=======================================================================================================================
@router.callback_query(F.data)
async def handle_product_or_menu(call: CallbackQuery, state: FSMContext):
    try:
        # Red list tugmalar
        red_list = (
            "drink_cool", "food_hot_food", "food_fast_food",
            "food_salad", "food_dessert",
            "✅_tastiqlash", "⬅️_ortga", "❎_bekor_qilish", "cancel",
            "ready","not_ready","paid","not_yet","not_paid"

        )

        if call.data in red_list:
            # 🔹 Kategoriya yoki maxsus tugma bo‘lsa
            await call.answer()

            if call.data.startswith("food_") or call.data == "drink_cool":
                # 👉 Kategoriya bo‘lsa menyu chiqarish
                menu = await get_food_menu(call.data)
                await call.message.edit_reply_markup(reply_markup=menu)
            else:
                # 👉 Maxsus tugmalarni alohida ishlash
                await call.answer("Bu tugma ishlashini qo‘shish kerak")

            return  # Shu yerda return qilamiz, keyingi kodga o‘tmasin

        # 🔹 Product callback (faqat raqamli)
        if call.data.isdigit():
            product_id = int(call.data)
            prod = await db.select_product(product_id=product_id)
            await state.update_data(product_id=product_id)

            await call.message.answer(
                f"❗️❗️({prod['product_name']}) ni savatga qo‘shish uchun tastiqlang\n"
                f"⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️",
                reply_markup=order_menu
            )
            await call.answer("Mahsulot tanlandi")
        else:
            await call.answer("❗ Noto‘g‘ri callback data")
            print(call.data)

    except Exception as e:
        logger.error(f"ERROR: {e}")
#=======================================================================================================================
#     1️⃣-dona
#=======================================================================================================================
@router.message(F.text == "1️⃣-dona")
async def add_one_item(message: Message, state: FSMContext):
    await message.delete()

    data = await state.get_data()
    product_id = data.get("product_id")

    if not product_id:
        await message.answer("❗ Avval mahsulot tanlang!",reply_markup=order_bosh_menu)
        return

    # DB dan productni olish
    product = await db.select_product(product_id=int(product_id))

    await db.add_orders(
        user_name=message.from_user.full_name,
        telegram_id=message.from_user.id,
        product_name=product["product_name"],
        order_cost=product["cost"]
    )

    await state.clear()
    await message.answer(f"🛒 1 dona {product["product_name"]} savatga qo‘shildi!", reply_markup=pak_menu)




#=======================================================================================================================
#     🔢-Koproq
#=======================================================================================================================

@router.message(F.text == "🔢-Koproq")
async def ask_quantity(message: Message, state: FSMContext):
    await message.delete()

    await state.set_state(PersonalData.order_count)
    await message.answer("📥 Buyurtma sonini kiriting (1–15):")

@router.message(PersonalData.order_count)
async def process_quantity(message: Message, state: FSMContext):
    data = await state.get_data()
    print('!!!!!!!!!!!!!!!!!!!!!',data)
    product_id = data.get("product_id")
    product_n=await db.select_product(product_id=int(data['product_id']))
    print('??????????????????????',product_n)
    print('######################', type(product_n))
    if not message.text.isdigit():
        await message.delete()
        await message.answer(f"❗({product_n['product_name']}) Faqat son kiriting!",reply_markup=order_menu)
        return

    qty = int(message.text)
    if qty < 1 or qty > 15:
        await message.delete()
        await message.answer(f"❗({product_n['product_name']}) soni 1 dan 15 gacha bo‘lishi kerak!",reply_markup=order_menu)
        return

    data = await state.get_data()
    product_id = data.get("product_id")

    if not product_id:
        await message.answer("❗ Avval mahsulot tanlang!")
        return

    # Productni olish
    product = await db.select_product(product_id=int(product_id))

    # 🛒 Qty marta qo‘shamiz
    for i in range(qty):
        await db.add_orders(
            user_name=message.from_user.full_name,
            telegram_id=message.from_user.id,
            product_name=product["product_name"],
            order_cost=product["cost"]
        )

    await state.clear()
    await message.answer(f"🛒 {qty} dona {product["product_name"]} savatga qo‘shildi!", reply_markup=pak_menu)


#=======================================================================================================================
#     🛒 Tozalash
#=======================================================================================================================
@router.message(F.text == "🛒 Tozalash")
async def ask_quantity(message: Message ):
    await message.delete()
    await message.answer("Savatni tozalamoqchimisiz?",reply_markup=bekor_menu)

#------------------------
#  🛒 Savatni tozalash
#------------------------
@router.message(F.text=="🛒 Savatni tozalash")
async def bosh_order_list(message: Message):
    await message.delete()
    user = message.from_user
    idisi = user.id
    await db.delete_order(idisi)
    await message.answer("Savat tozalandi",reply_markup=order_menu)


#=======================================================================================================================
#      🧾 Savatni korish
#=======================================================================================================================

@router.message(F.text=="🧾 Savatni korish")
async def bosh_order_list(message: Message, state: FSMContext):
    await message.delete()
    await state.set_state(PersonalData.order_show)
    user = message.from_user
    idisi = user.id
    #order_list = await db.select_all_orders()
    order_list = await db.select_all_order(idisi)
    print('111111111',type(order_list))
    print('>>>>>>>>',order_list)
    try:
        if  order_list:
            orderlar = order_list
            n=1
            cost_summ = 0
            orders_list = ""
            answer_list = f"Mijoz:  {order_list[-1]['user_name']} \n\nvaqti :{order_list[-1]['created_at']}\n\nBuyurtmalar:\n"
            for order in orderlar:
                list_text = f"{n} _ {order['product_name']} - {order['order_cost']} so'm\n"
                n = n + 1
                orders_list += list_text
                cost=order['order_cost']
                cost_summ += cost

            answer_list = answer_list + orders_list
            await message.answer(f"{answer_list}\nUmumiy narh: {cost_summ} so'm ", reply_markup=order_menu)
           # return order_pakage = [order_list, answer_list, cost_summ, idisi]
        else:
            await message.answer("Savat bo'sh", reply_markup=order_bosh_menu)
    except Exception as e:
        logger.error(f"ERROR: {e}")

#=======================================================================================================================
#  ⛔️ Bekor qolish
#=======================================================================================================================
@router.message(F.text=="⛔️ Bekor qolish")
async def bosh_order_list(message: Message):
    await message.delete()
    await message.answer("Buyurtmani bekor qilaymi?",reply_markup=cence_menu)

#------------------------
#⛔️ Bekor qilish!
#------------------------
@router.message(F.text=="⛔️ Bekor qilish!")
async def bosh_order_list(message: Message):
    await message.delete()
    await message.answer("⛔️⛔️⛔️ Buyurtmani bekor qilindi",reply_markup=bosh_menu)
#------------------------
#🔝 Orqaga qaytish
#------------------------
@router.message(F.text=="🔝 Orqaga qaytish")
async def bosh_order_list(message: Message):
    await message.delete()
    await message.answer("Mahsulot  tanlang",reply_markup=order_menu)







