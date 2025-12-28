from datetime import datetime, timedelta
from aiogram import Router, F
import logging
from aiogram.types import ContentType, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from loader import db, bot
from keyboards.inline.kb_inl_prod import order_ready_kb, payment_check_kb,delivery_check_kb,just_pay_check_kb
from keyboards.inline.kb_inl_prod import(
    order_bosh_menu,
    order_food_menu,
    get_food_menu,
    order)
from loader import db
from data.config import ADMINS
from utils.db_api.db_all import Database
from states.admin import (
    AdminTurnState,
    AdminProductStates,
    AdminOrderIdState,
    AdminDeleteProductState,
    AdminClearOrdersState,
    UserOrderState,
    AdminReviewState,
    AdminInvoiceControlState,
    AdminClearOrderState

)
from keyboards.default.kb_default import (
    admin_menu,
    back_kb,
    confirm_clear_kb,
    measurement_kb,
    type_kb,
    under_food_kb,
    turn_kb,del_menu,
    bosh_menu,
    menu_a, invoices,
    menu_u, user_menu,back_kb_u,
confirm_2_kb,
confirm_1_kb)


logger = logging.getLogger(__name__)
router = Router()
#=======================================================================================================================
#   👤 ⚙️ QOLLANMA
#=======================================================================================================================
@router.message(F.text=="⚙️ QOLLANMA")
async def bot_qollanma(message: Message):
    await message.delete()
    """
    Admin panel va User panelga kirish
    """
    user = message.from_user
    print(f"🔑 ADMINS: {ADMINS}")
    print(f"👤 User ID: {user.id}")
    print(user)

    # Admin tekshiruvi
    if user.id in ADMINS:
       await message.answer("Qollanma",reply_markup=menu_a)
    else:
        await message.answer("Qollanma",reply_markup=menu_u)

@router.message(F.text == "⬅️_Orqaga")
async def bot_qollanma(message: Message):

    await message.delete()
    await message.answer("Admin menyu", reply_markup=menu_a)

@router.message(F.text == "⏪_Orqaga")
async def bot_qollanma(message: Message):

    await message.delete()
    await message.answer("Admin menyu", reply_markup=menu_u)

#=======================================================================================================================
#   👤 Admin panel
#=======================================================================================================================
BOT_PAUSED = False

# --- helper ---
def is_admin(user_id: int) -> bool:
    """Admin yoki admi ema tekshirish"""
    return user_id in ADMINS

def fmt_order_row(row: dict) -> str:
    """Ohirgi yetti kunlik buyurtma shakillantirish har bir buyurtmaning matn korinishini shakillantirib olyapman"""
    # Expected keys: user_name, created_at, in_pak, total_cost, order_pak_id, phone
    ca = row.get('created_at')
    if isinstance(ca, datetime):
        ca_str = ca.strftime("%Y-%m-%d %H:%M")
    else:
        ca_str = str(ca)[:16]
    text = f"Mijoz: {row.get('user_name')}\nVaqti: {ca_str}\n\nBuyurtmalar:\n{row.get('in_pak')}\n\n"
    text += f"Umumiy narx: {row.get('total_cost')} so'm\n"
    text += f"Buyurtma ID: {row.get('order_pak_id')}\n"
    text += f"User: {row.get('user_name')}\n"
    text += f"Telefon: {row.get('phone')}"
    return text

# =========================
# Admin panel ochish
# =========================
@router.message(F.text == "👤 Admin panel")

async def bot_admin(message: Message, state: FSMContext):
    """endi haqiyqi admin panel faqat adminlar uchun"""
    await message.delete()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Siz admin emassiz!")
    await state.clear()
    await message.answer("🔐 Admin panel", reply_markup=admin_menu)

# Bosh menyuga qaytish
@router.message(F.text == "⬅️ Bosh menyu")
async def back_main(message: Message, state: FSMContext):
    await message.delete()
    await state.clear()
    await message.answer("🏠 Bosh menyu", reply_markup=bosh_menu)


# User panel ochish
# =========================
@router.message(F.text == "👥 User panel")
async def bot_admin(message: Message, state: FSMContext):
    await message.delete()
    await state.clear()
    await message.answer("🔐 User panel", reply_markup=user_menu)






# =========================
# All orders (oxirgi 7 kun)
# =========================
@router.message(F.text == "All orders")
async def all_orders_handler(message: Message):
    """ bu ohirgi yetti kunlik buyurtmalarni qaytaradi"""
    await message.delete()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")
    rows = await db.select_all_order_pac()  # list of records
    if not rows:
        return await message.answer("❕ Oxirgi 7 kunda buyurtmalar topilmadi.")
    cutoff = datetime.utcnow() - timedelta(days=7)
    recent = [dict(r) for r in rows if isinstance(r.get('created_at'), datetime) and r.get('created_at') >= cutoff]
    if not recent:
        return await message.answer("❕ Oxirgi 7 kunda buyurtmalar topilmadi.")
    for r in recent:
        await message.answer(fmt_order_row(r))
# =========================
# My orders (barchasi)
# =========================

@router.message(F.text == "My orders")
async def my_orders_handler(message: Message):
    await message.delete()

    user_id = message.from_user.id

    # Foydalanuvchining barcha buyurtmalari
    rows = await db.execute(
        "SELECT * FROM Order_pak WHERE telegram_id=$1 ORDER BY created_at DESC",
        user_id,
        fetch=True
    )

    if not rows:
        return await message.answer("❕ Sizda buyurtmalar mavjud emas.")

    # Har bir buyurtmani chiqaramiz
    for r in rows:
        await message.answer(fmt_order_row(dict(r)))

# =========================
# Order ID qidirish
# =========================
@router.message(F.text == "Order ID")
async def order_id_start(message: Message, state: FSMContext):
    await message.delete()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")
    await state.set_state(AdminOrderIdState.waiting_for_id)
    await message.answer("🆔 Iltimos buyurtma ID sini kiriting (faqat son)", reply_markup=back_kb)

@router.message(AdminOrderIdState.waiting_for_id)
async def order_id_receive(message: Message, state: FSMContext):
    text = message.text.strip()
    if text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("🔙 Admin menyuga qaytildi", reply_markup=admin_menu)
    if not text.isdigit():
        return await message.answer("❗ Iltimos faqat raqam kiriting.")
    oid = int(text)
    row = await db.execute("SELECT * FROM Order_pak WHERE order_pak_id=$1", oid, fetchrow=True)
    if not row:
        return await message.answer("❗ ID topilmadi. Ortga qaytish uchun ⬅️_Ortga bosing.", reply_markup=back_kb)
    await message.answer(fmt_order_row(dict(row)), reply_markup=admin_menu)
    await state.clear()

#==========================
# My oder ID qidirish
# =========================
@router.message(F.text == "My oder ID")
async def order_id_start(message: Message, state: FSMContext):
    await message.delete()
    await state.set_state(UserOrderState.waiting_for_id)
    await message.answer("🆔 Iltimos buyurtma ID sini kiriting (faqat son)", reply_markup=back_kb_u)

@router.message(UserOrderState.waiting_for_id)
async def order_id_receive(message: Message, state: FSMContext):
    user_id = message.from_user.id
    text = message.text.strip()

    if text == "↩️_Orqaga":
        await state.clear()
        return await message.answer("🔙 Asosiy menyuga qaytildi", reply_markup=user_menu)

    if not text.isdigit():
        return await message.answer("❗ Iltimos faqat raqam kiriting.")

    oid = int(text)
    row = await db.execute("SELECT * FROM Order_pak WHERE order_pak_id=$1", oid, fetchrow=True)

    if not row:
        return await message.answer("❗ ID topilmadi. Orqaga qaytish uchun ↩️_Orqaga bosing.", reply_markup=back_kb_u)

    if row["telegram_id"] != user_id:
        return await message.answer("❗ Boshqa mijozning buyurtmasi ko‘rsatilmaydi!", reply_markup=back_kb_u)

    await message.answer(fmt_order_row(dict(row)), reply_markup=user_menu)
    await state.clear()


# =========================
# Clear orders
# =========================
@router.message(F.text == "Clear orders")
async def clear_orders_start(message: Message, state: FSMContext):
    """ Ikki etapli tastiqlash bilan barcha ordelar va invoyslarni o'chiradi"""
    await message.delete()

    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")

    await state.set_state(AdminClearOrderState.confirm_1)
    await message.answer(
        "⚠️ Barcha buyurtmalarni o‘chirmoqchimisiz?",
        reply_markup=confirm_1_kb
    )
@router.message(AdminClearOrderState.confirm_1)
async def clear_orders_confirm_1(message: Message, state: FSMContext):
    text = message.text.strip()

    if text == "Cancel":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)

    if text == "Yes":
        await state.set_state(AdminClearOrderState.confirm_2)
        return await message.answer(
            "🚨 DIQQAT!\n\n"
            "❗ Bu amal QAYTARILMAYDI.\n"
            "❓ CHINDAN HAM barcha buyurtmalarni o‘chirmoqchimisiz?",
            reply_markup=confirm_2_kb
        )

    await message.answer("Iltimos, 'Yes' yoki 'Cancel' tugmasini tanlang.")

@router.message(AdminClearOrderState.confirm_2)
async def clear_orders_confirm_2(message: Message, state: FSMContext):
    text = message.text.strip()

    if text == "Cancel":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)

    if text == "YES, I AM SURE":
        await message.answer("⏳ Buyurtmalar o‘chirilmoqda...")

        await db.execute("DELETE FROM Order_pak", execute=True)
        await db.execute("DELETE FROM Invoice", execute=True)

        await state.clear()
        return await message.answer(
            "✅ Barcha buyurtmalar butunlay o‘chirildi.",
            reply_markup=admin_menu
        )

    await message.answer("Iltimos, aniq tugmani tanlang.")

# =========================
# Add Product flow
# =========================
@router.message(F.text == "Add Product")
async def add_product_start(message: Message, state: FSMContext):
    """Menyuga yangi mahsulot qoshishi boshlanishi"""
    await message.delete()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")
    await state.set_state(AdminProductStates.waiting_name)
    await state.update_data(product_temp={})
    await message.answer("Mahsulot nomini kiriting (faqat matn). Bekor qilish uchun ⬅️_Ortga", reply_markup=back_kb)

@router.message(AdminProductStates.waiting_name)
async def add_product_name(message: Message, state: FSMContext):
    if message.text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)
    name = message.text.strip()
    if not name:
        return await message.answer("❗ Nom bo‘sh bo‘lishi mumkin emas.")
    data = await state.get_data()
    tmp = data.get("product_temp", {})
    tmp['product_name'] = name
    await state.update_data(product_temp=tmp)
    await state.set_state(AdminProductStates.waiting_price)
    await message.answer("Mahsulot narxini kiriting (integer, 0 dan katta, <=1000000):", reply_markup=back_kb,parse_mode = None)


@router.message(AdminProductStates.waiting_price)
async def add_product_price(message: Message, state: FSMContext):
    if message.text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)
    text = message.text.strip()
    if not text.isdigit():
        return await message.answer("❗ Narx faqat raqam bo‘lishi kerak.")
    price = int(text)
    if price <= 0 or price > 1_000_000:
        return await message.answer("❗ Narx 0 < narx <= 1000000 bo‘lishi kerak.")
    data = await state.get_data()
    tmp = data.get("product_temp", {})
    tmp['cost'] = price
    await state.update_data(product_temp=tmp)
    await state.set_state(AdminProductStates.waiting_measurement)
    await message.answer("O‘lchov turini tanlang:", reply_markup=measurement_kb)

@router.message(AdminProductStates.waiting_measurement)
async def add_product_measure(message: Message, state: FSMContext):
    text = message.text.strip()
    if text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)
    if text not in ("dona", "bir-pors", "1 kg"):
        return await message.answer("❗ Iltimos tugmalardan tanlang.")
    data = await state.get_data()
    tmp = data.get("product_temp", {})
    tmp['measurement'] = text
    await state.update_data(product_temp=tmp)
    await state.set_state(AdminProductStates.waiting_type)
    await message.answer("Mahsulot turini tanlang:", reply_markup=type_kb)

@router.message(AdminProductStates.waiting_type)
async def add_product_type(message: Message, state: FSMContext):
    text = message.text.strip()
    if text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)
    if text not in ("food", "drink"):
        return await message.answer("❗ Iltimos tugmalardan tanlang.")
    data = await state.get_data()
    tmp = data.get("product_temp", {})
    tmp['type_of_product'] = text
    await state.update_data(product_temp=tmp)
    if text == "drink":
        tmp['under_type_of_product'] = 'cool'
        await db.add_product(
            product_name=tmp['product_name'],
            cost=tmp['cost'],
            measurement=tmp.get('measurement', 'dona'),
            type_of_product=tmp['type_of_product'],
            under_type_of_product=tmp['under_type_of_product'],
            product_photo=None
        )
        await state.clear()
        return await message.answer("✅ Ichimlik qo‘shildi.", reply_markup=admin_menu)
    # food -> choose under type
    await state.set_state(AdminProductStates.waiting_under_type)
    await message.answer("Taom turini tanlang:", reply_markup=under_food_kb)

@router.message(AdminProductStates.waiting_under_type)
async def add_product_under_type(message: Message, state: FSMContext):
    text = message.text.strip()
    if text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)
    mapping = {
        "hot food": "hot_food",
        "fast food": "fast_food",
        "salat": "salad",
        "dessert": "dessert"
    }

    if message.text not in mapping:
        return await message.answer("❗ Tugmalardan tanlang.")

    tmp = (await state.get_data()).get("product_temp", {})
    tmp["under_type_of_product"] = mapping[message.text]

    await state.update_data(product_temp=tmp)
    await state.set_state(AdminProductStates.waiting_photo)
    await message.answer("📸 Mahsulot rasmini yuboring:", reply_markup=back_kb)


@router.message(AdminProductStates.waiting_photo)
async def add_product_photo(message: Message, state: FSMContext):
    # ORTGA
    if message.text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)

    photo_id = None

    # Agar oddiy rasm bo'lsa
    if message.photo:
        photo_id = message.photo[-1].file_id

    # Agar fayl sifatida yuborilgan rasm bo'lsa
    elif message.document and message.document.mime_type.startswith("image/"):
        photo_id = message.document.file_id

    # Agar album (media group) bo'lsa
    elif message.media_group_id:
        media = message.photo or message.document
        if media:
            if message.photo:
                photo_id = message.photo[-1].file_id
            elif message.document and message.document.mime_type.startswith("image/"):
                photo_id = message.document.file_id

    # Agar rasm topilmasa
    if not photo_id:
        return await message.answer("❗ Iltimos mahsulot rasmini yuboring (foto yoki fayl).")

    # State'dan vaqtinchalik ma'lumotlarni olish
    tmp = (await state.get_data()).get("product_temp")
    if not tmp:
        await state.clear()
        return await message.answer("❗ Mahsulot ma'lumotlari topilmadi. Iltimos, qayta urinib ko‘ring.", reply_markup=admin_menu)

    tmp["product_photo"] = photo_id

    # DB ga yozamiz
    await db.add_product(
        product_name=tmp["product_name"],
        cost=tmp["cost"],
        measurement=tmp["measurement"],
        type_of_product=tmp["type_of_product"],
        under_type_of_product=tmp["under_type_of_product"],
        product_photo=tmp["product_photo"]
    )

    await state.clear()
    await message.answer("✅ Mahsulot rasimi bilan birga qo‘shildi.", reply_markup=admin_menu)



# =========================
# All menu - show products
# =========================
@router.message(F.text == "All menu")
async def all_menu_handler(message: Message):
    """ Menyudagi barcha mahsulotni chiqaradi """
    await message.delete()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")
    products = await db.select_all_products()
    if not products:
        return await message.answer("Mahsulotlar topilmadi.")
    lines = []
    for p in products:
        lines.append(f"{p['product_id']}. {p['product_name']} — {p['cost']} — {p['type_of_product']} / {p['under_type_of_product']}")
    # send in chunks
    chunk = 20
    for i in range(0, len(lines), chunk):
        await message.answer("\n".join(lines[i:i+chunk]))

# =========================
# Delete product flow
# =========================
@router.message(F.text == "Delate product")
async def delete_product_start(message: Message, state: FSMContext):
    await message.delete()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")

    await state.set_state(AdminDeleteProductState.waiting_for_product_id)
    await message.answer("Iltimos product ID ni kiriting (faqat son).", reply_markup=back_kb)

#====================
# 1️⃣ ID qabul qilish
#====================
@router.message(AdminDeleteProductState.waiting_for_product_id)
async def delete_product_receive(message: Message, state: FSMContext):
    text = message.text.strip()

    if text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("Bekor qilindi.", reply_markup=admin_menu)

    if not text.isdigit():
        return await message.answer("❗ Faqat raqam kiriting.")

    pid = int(text)

    row = await db.execute(
        "SELECT * FROM Products WHERE product_id=$1", pid, fetchrow=True
    )

    if not row:
        return await message.answer(
            "❗ Mahsulot topilmadi. Ortga uchun ⬅️_Ortga tugmasini bosing."
        )

    await state.update_data(prod_to_del=pid)

    await state.set_state(AdminDeleteProductState.waiting_for_confirm)

    await message.answer(
        f"Topildi: {row['product_id']}. {row['product_name']} — {row['cost']}\n"
        f"O‘chirish uchun 'Delete' ni bosing yoki ⬅️_Ortga",
        reply_markup=del_menu
    )


# 2️⃣ Delete tasdiqlash
@router.message(AdminDeleteProductState.waiting_for_confirm)
async def delete_product_confirm(message: Message, state: FSMContext):
    text = message.text.strip()

    if text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("Bekor qilindi.", reply_markup=admin_menu)

    if text == "Delete":
        data = await state.get_data()
        pid = data.get("prod_to_del")

        await db.execute(
            "DELETE FROM Products WHERE product_id=$1", pid, execute=True
        )

        await state.clear()
        return await message.answer("✅ Mahsulot o'chirildi.", reply_markup=admin_menu)

    return await message.answer("Iltimos 'Delete' tugmasini bosing yoki ⬅️_Ortga.")

# =========================
# Users list
# =========================
@router.message(F.text == "Users")

async def users_list_handler(message: Message):

    await message.delete()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")
    users = await db.select_all_users()
    if not users:
        return await message.answer("Foydalanuvchilar topilmadi.")
    lines = [f"{u['id']}. {u['full_name']} — {u['telegram_id']} — {u.get('phone','')}" for u in users]
    chunk = 20
    for i in range(0, len(lines), chunk):
        await message.answer("\n".join(lines[i:i+chunk]))

# =========================
# Turn off/on bot
# =========================
@router.message(F.text == "Turn (off-on) bot")
async def turn_bot_start(message: Message, state: FSMContext):
    await message.delete()

# =========================
# 🌌 ADD PHOTO – 1-STEP (product id so‘rash)
# =========================

@router.message(F.text == "🌌 Add photo")
async def ask_product_id_for_photo(message: Message, state: FSMContext):
    await state.clear()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")

    await state.set_state(AdminProductStates.waiting_photo_product_id)
    await message.answer("Rasm qo‘shmoqchi bo‘lgan mahsulot ID sini kiriting:", reply_markup=back_kb)

@router.message(AdminProductStates.waiting_photo_product_id)
async def get_photo_product_id(message: Message, state: FSMContext):

    if message.text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)

    if not message.text.isdigit():
        return await message.answer("❗ ID faqat raqam bo‘lishi kerak.")

    pid = int(message.text)

    product = await db.get_product(product_id=pid)
    if not product:
        return await message.answer("❗ Bunday ID yo‘q.")

    await state.update_data(photo_product_id=pid)
    await state.set_state(AdminProductStates.waiting_photo_file)

    await message.answer(
        f"📸 Endi {product[0]['product_name']} uchun rasm yuboring.\n"
        f"Har qanday format bo‘ladi: JPG/PNG/Webp va hokazo.\n\n"
        f"Bekor qilish uchun ⬅️_Ortga",
        reply_markup=back_kb
    )

@router.message(AdminProductStates.waiting_photo_file, F.content_type.in_({ContentType.PHOTO, ContentType.DOCUMENT, ContentType.TEXT}))
async def save_product_photo(message: Message, state: FSMContext):
    if message.text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("❗ Bekor qilindi.", reply_markup=admin_menu)

    data = await state.get_data()
    pid = data.get("photo_product_id")

    # Photo
    if message.photo:
        file_id = message.photo[-1].file_id
    # Fayl (document)
    elif message.document and message.document.mime_type.startswith("image/"):
        file_id = message.document.file_id
    else:
        return await message.answer("❗ Iltimos, rasm yuboring yoki ⬅️_Ortga tugmasini bosing.", reply_markup=back_kb)

    await db.update_product_photo(product_id=pid, product_photo=file_id)
    await state.clear()
    await message.answer("✅ Rasm yuklandi va saqlandi!", reply_markup=admin_menu)



#==========================
# All reviews
# =========================
@router.message(F.text == "All reviews")
async def admin_all_reviews(message: Message):
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")

    reviews = await db.select_last_7_days_reviews()

    if not reviews:
        return await message.answer("❗ Oxirgi 7 kun ichida izohlar yo‘q.")

    text = "📋 *Oxirgi 7 kunlik izohlar:*\n\n"

    for r in reviews:
        text += (
            f"🆔 ID: {r['review_id']}\n"
            f"👤 {r['user_name']}\n"
            f"🍽 {r['product_name']}\n"
            f"⭐️ {r['review_mark']}\n"
            f"💬 {r['review_text']}\n"
            f"📅 {r['created_at']}\n"
            f"-------------------------\n"
        )

    # ⛔ Telegram cheklovi: 4096 belgidan oshsa — bo‘lib yuboramiz
    MAX_LEN = 4000
    if len(text) <= MAX_LEN:
        return await message.answer(text)

    # ✂️ Uzun matnni bo‘lib yuborish
    parts = [text[i:i+MAX_LEN] for i in range(0, len(text), MAX_LEN)]

    for part in parts:
        await message.answer(part)

# =========================
# Delete review"
# =========================

@router.message(F.text == "Delete review")
async def delete_review_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")

    await state.set_state(AdminReviewState.waiting_review_id)
    await message.answer("❗ O‘chirmoqchi bo‘lgan review ID raqamini kiriting.\n\nBekor qilish uchun ⬅️_Ortga", reply_markup=back_kb)
@router.message(AdminReviewState.waiting_review_id)
async def delete_review_finish(message: Message, state: FSMContext):
    text = message.text.strip()

    if text == "⬅️_Ortga":
        await state.clear()
        return await message.answer("Bekor qilindi.", reply_markup=admin_menu)

    if not text.isdigit():
        return await message.answer("❗ ID faqat raqam bo‘lishi kerak.")

    review_id = int(text)

    existed = await db.get_review_by_id(review_id)

    if not existed:
        return await message.answer("❗ Bunday ID li review topilmadi.")

    await db.delete_review(review_id)

    await state.clear()
    await message.answer("🗑 Review o‘chirildi!", reply_markup=admin_menu)


# =========================
# 🧾 Invoices
# =========================

@router.message(F.text=="🧾 Invoices")
async def invoice_menyu(message: Message, state: FSMContext):
    await message.delete()
    if not is_admin(message.from_user.id):
        return await message.answer("🚫 Faqat adminlar uchun.")
    await message.answer("Buyurtma nazorati bo'limi",reply_markup=invoices)
@router.message(F.text.in_("⏪ Cancel"))
async def cancel_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❗ Bekor qilindi.",
        reply_markup=admin_menu
    )

@router.message(F.text == "🕘 Buyurtmalar (tayyor)")
async def ready_orders_handler(message: Message, state: FSMContext):
    await message.delete()
    await state.clear()
    await state.set_state(AdminInvoiceControlState.waiting_order_status)

    invoices = await db.get_not_readies()  # TO‘G‘RI funksiya

    if not invoices:
        return await message.answer(
            "Hozircha tayyor holatdagi buyurtmalar yo‘q ❌"
        )

    emoji = {
        "0": "0️⃣", "1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣",
        "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣"
    }

    for invoice in invoices:
        order_id_emoji = "".join(emoji[d] for d in str(invoice["order_id"]))

        await message.answer(
            f"🕘 [{order_id_emoji}]\n"
            f"🧾 Buyurtma tayyor ✅\n\n"
            f"🆔 Buyurtma ID: {invoice['order_id']}\n"
            f"💰 Summa: {invoice['total_cost']} so'm\n"
            f"👤 Buyurtmachi: {invoice['user_name']}\n"
            f"🆔 User ID: {invoice['user_id']}\n"
            f"📞 Tel: {invoice['phone']}\n"
            f"📦 Buyurtma holati: {invoice['order_status']}\n"
            f"💳 To‘lov turi: {invoice['payment_method']}\n"
            f"💵 To‘lov holati: {invoice['payment_status']}\n"
            f"🚚 Yetkazib berish: {invoice['delivery_status']}",
            reply_markup=order_ready_kb(invoice["order_id"])
        )



@router.callback_query(
    AdminInvoiceControlState.waiting_order_status,
    F.data.startswith("ready:")
)
async def handle_product_menu(call: CallbackQuery, state: FSMContext):
    """buyurtma berishda tolov usuliga qarab mahsulot tayyor bolishi bilan """
    try:
        # 1️⃣ order_id ni callback’dan olamiz
        order_id = int(call.data.split(":")[1])

        # 2️⃣ BITTA invoice olamiz
        invoice = await db.get_invoice(order_id)
        payment_method = invoice[0]["payment_method"]
        user_phone = invoice[0]["phone"]
        cost = invoice[0]["total_cost"]
        print(payment_method)
        print(invoice)
        if not invoice:
            raise Exception("Invoice topilmadi")

        user_chat_id = invoice[0]['user_id']

        # 3️⃣ Statuslarni yangilaymiz
        if payment_method == "self_payment":
            await db.update_ready_status(
                order_id=order_id,
                order_status="ready"
            )

            await db.update_payment_status(
                order_id=order_id,
                payment_status="waiting_payment"
            )

            # 4️⃣ Userga xabar
            await bot.send_message(user_chat_id, text=
            f"🟢 Buyurtmangiz tayyor. Buyurtma ID: {order_id}\n"
            f"To‘lovni amalga oshirib buyurtmani olib ketishingiz mumkin."
            f"Buyurtma narhi: {cost} so'm, => to'lanmagan\nKuryer hizmati : mijoz o'zi oladi "
                                   )

            # 5️⃣ Adminlarga xabar
            admin_id = ADMINS[0]
            print(admin_id)
            print(ADMINS)
            await bot.send_message(
                admin_id,
                f"📦 Buyurtma №{order_id} tayyor bo‘ldi. Mijoz Buyurtmani uzi olib ketadi\n"
                f"Mijoz raqami {user_phone}\n"
                f"Summasi {cost} so'm"
            )

            await call.answer("✅ Buyurtma tayyor deb belgilandi")

        elif payment_method == "by_courier":
            await db.update_ready_status(
                order_id=order_id,
                order_status="ready"
            )

            await db.update_payment_status(
                order_id=order_id,
                payment_status="waiting_payment"
            )
            await  db.update_delivery_status(
                order_id=order_id,
                delivery_status="on_the_way"
            )

            # 4️⃣ Userga xabar
            await bot.send_message(user_chat_id, text=
            f"🟢 Buyurtmangiz tayyor. Buyurtma ID: {order_id}\n"
            f" Kuryer tez orada  siz bilan aloqaga chiqadi. ❕Iltimos buyurtmani yetkazib berisshda muammo bolmasligi uchun sizning"
            f"{user_phone} nomeringiz ishlab turishini taminlang\n Buyurtma hamda kuryer hizmatini to‘lovni  kuryer orqali amalga oshiring"
            f"Buyurtma narhi: {cost} so'm, => to'lanmagan\n Kuryer hizmati : (masofaga qarab) => to'lanmagan ")

            # 5️⃣ Adminlarga xabar
            admin_id = ADMINS[0]
            print(admin_id)
            print(ADMINS)
            await bot.send_message(
                admin_id,
                f"📦 Buyurtma №{order_id} tayyor bo‘ldi. Mijoz tolovni kuryer orqali amalga oshiradi\n"
                f"Mijoz raqami {user_phone}\n"
                f"Summasi {cost} so'm"
            )

            await call.answer("✅ Buyurtma tayyor deb belgilandi")

        elif payment_method == "click_p":
            await db.update_ready_status(
                order_id=order_id,
                order_status="ready"
            )

            await db.update_payment_status(
                order_id=order_id,
                payment_status="paid_p"
            )
            await  db.update_delivery_status(
                order_id=order_id,
                delivery_status="on_the_way"
            )

            # 4️⃣ Userga xabar
            await bot.send_message(user_chat_id, text=
            f"🟢 Buyurtmangiz tayyor. Buyurtma ID: {order_id}\n"
            f" Kuryer tez orada  siz bilan aloqaga chiqadi. ❕Iltimos buyurtmani yetkazib berisshda muammo bolmasligi uchun sizning"
            f"{user_phone} nomeringiz ishlab turishini taminlang\n Buyurtma uchun to'lovni amalga oshirgansizkuryer hizmati uchun tolovni esa kuryer orqali amalga oshiring"
            f"Buyurtma narhi: {cost} so'm => tolangan,\n Kuryer hizmati : (masofaga qarab) => to'lanmagan ")

            # 5️⃣ Adminlarga xabar
            admin_id = ADMINS[0]
            print(admin_id)
            print(ADMINS)
            await bot.send_message(
                admin_id,
                f"📦 Buyurtma №{order_id} tayyor bo‘ldi. Mijoz buyurtma uchun to'lovni amalga oshirgan kuryer hizmati uchun to'lo kuryerni "
                f"o'zi orqali amalga oshiradi\n"
                f"Mijoz raqami {user_phone}\n"
                f"Summasi {cost} so'm"
            )

            await call.answer("✅ Buyurtma tayyor deb belgilandi")

        elif payment_method == "click_all":
            await db.update_ready_status(
                order_id=order_id,
                order_status="ready"
            )

            await db.update_payment_status(
                order_id=order_id,
                payment_status="paid_all"
            )
            await  db.update_delivery_status(
                order_id=order_id,
                delivery_status="on_the_way"
            )

            # 4️⃣ Userga xabar
            await bot.send_message(user_chat_id, text=
            f"🟢 Buyurtmangiz tayyor. Buyurtma ID: {order_id}\n"
            f" Kuryer tez orada  siz bilan aloqaga chiqadi. ❕Iltimos buyurtmani yetkazib berisshda muammo bolmasligi uchun sizning"
            f" {user_phone} nomeringiz ishlab turishini taminlang\n Buyurtma hamda kuryer hizmati uchun to'lovni amalga oshirgansiz\n"
            f"Buyurtma narhi: {cost} so'm => tolangan,\n Kuryer hizmati : (masofaga qarab) => tolangan ")

            # 5️⃣ Adminlarga xabar
            admin_id = ADMINS[0]
            print(admin_id)
            print(ADMINS)
            await bot.send_message(
                admin_id,
                f"📦 Buyurtma №{order_id} tayyor bo‘ldi. Mijoz buyurtma hamda kuryer hizmati uchun to'lovni amalga oshirgan "
                f"o'zi orqali amalga oshiradi\n"
                f"Mijoz raqami {user_phone}\n"
                f"Summasi {cost} so'm"
            )

            await call.answer("✅ Buyurtma tayyor deb belgilandi")



    except Exception as e:
        await call.answer("⚠️ Xatolik yuz berdi", show_alert=True)
        print("FINISH_ORDER ERROR:", e)

@router.message(F.text == "💱 Tolov kutilmoqda ()")
async def unpaid_invoices(message: Message, state: FSMContext):
    await message.delete()
    await state.clear()
    await state.set_state(AdminInvoiceControlState.waiting_payment_status)

    invoices = await  db.get_unpaid_invoices()  # TO‘G‘RI funksiya

    if not invoices:
        return await message.answer(
            "Hozircha to'lovi kutilayotgan buyurtmalar yo‘q ❌"
        )

    emoji = {
        "0": "0️⃣", "1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣",
        "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣"
    }

    for invoice in invoices:
        order_id_emoji = "".join(emoji[d] for d in str(invoice["order_id"]))
        #invoicess = await db.get_invoice(invoice["order_id"])
        #invoice = invoicess[0]
        payment_method = invoice["payment_method"]
        if payment_method == "click_all" or payment_method =="click_p":
            await message.answer(
                f"💱 [{order_id_emoji}]\n"
                f"🧾 To'lov kutilmoqda✅\n\n"
                f"🆔 Buyurtma ID: {invoice['order_id']}\n"
                f"💰 Summa: {invoice['total_cost']} so'm\n"
                f"👤 Buyurtmachi: {invoice['user_name']}\n"
                f"🆔 User ID: {invoice['user_id']}\n"
                f"📞 Tel: {invoice['phone']}\n"
                f"📦 Buyurtma holati: {invoice['order_status']}\n"
                f"💳 To‘lov turi: {invoice['payment_method']}\n"
                f"💵 To‘lov holati: {invoice['payment_status']}\n"
                f"🚚 Yetkazib berish: {invoice['delivery_status']}",
                reply_markup=delivery_check_kb(invoice["order_id"])
            )

        elif payment_method == "self_payment":
            await message.answer(
                f"💱 [{order_id_emoji}]\n"
                f"🧾 To'lov kutilmoqda✅\n\n"
                f"🆔 Buyurtma ID: {invoice['order_id']}\n"
                f"💰 Summa: {invoice['total_cost']} so'm\n"
                f"👤 Buyurtmachi: {invoice['user_name']}\n"
                f"🆔 User ID: {invoice['user_id']}\n"
                f"📞 Tel: {invoice['phone']}\n"
                f"📦 Buyurtma holati: {invoice['order_status']}\n"
                f"💳 To‘lov turi: {invoice['payment_method']}\n"
                f"💵 To‘lov holati: {invoice['payment_status']}\n"
                f"🚚 Yetkazib berish: {invoice['delivery_status']}",
                reply_markup=just_pay_check_kb(invoice["order_id"])
            )

        elif payment_method == "by_courier":
            await message.answer(
                f"💱 [{order_id_emoji}]\n"
                f"🧾 To'lov kutilmoqda✅\n\n"
                f"🆔 Buyurtma ID: {invoice['order_id']}\n"
                f"💰 Summa: {invoice['total_cost']} so'm\n"
                f"👤 Buyurtmachi: {invoice['user_name']}\n"
                f"🆔 User ID: {invoice['user_id']}\n"
                f"📞 Tel: {invoice['phone']}\n"
                f"📦 Buyurtma holati: {invoice['order_status']}\n"
                f"💳 To‘lov turi: {invoice['payment_method']}\n"
                f"💵 To‘lov holati: {invoice['payment_status']}\n"
                f"🚚 Yetkazib berish: {invoice['delivery_status']}",
                reply_markup=payment_check_kb(invoice["order_id"]))




@router.message(F.text == "🛵 Kuryer")
async def ready_not_delivered(message: Message, state: FSMContext):
    await message.delete()
    await state.clear()
    await state.set_state(AdminInvoiceControlState.waiting_delivering_status)

    invoices = await db.get_not_delivered()  # TO‘G‘RI funksiya

    if not invoices:
        return await message.answer(
            "Hozircha yetkazib berishi kutilayotgan buyurtmalar yo‘q ❌"
        )

    emoji = {
        "0": "0️⃣", "1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣",
        "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣"
    }
    k = 0
    for invoice in invoices:

        order_id_emoji = "".join(emoji[d] for d in str(invoice["order_id"]))
        if invoice["payment_method"] == "click_p" or invoice["payment_method"] == "click_all":
            await message.answer(
                f"🕘 [{order_id_emoji}]\n"
                f"🧾 Buyurtma tayyor ✅\n\n"
                f"🆔 Buyurtma ID: {invoice['order_id']}\n"
                f"💰 Summa: {invoice['total_cost']} so'm\n"
                f"👤 Buyurtmachi: {invoice['user_name']}\n"
                f"🆔 User ID: {invoice['user_id']}\n"
                f"📞 Tel: {invoice['phone']}\n"
                f"📦 Buyurtma holati: {invoice['order_status']}\n"
                f"💳 To‘lov turi: {invoice['payment_method']}\n"
                f"💵 To‘lov holati: {invoice['payment_status']}\n"
                f"🚚 Yetkazib berish: {invoice['delivery_status']}",
                reply_markup=delivery_check_kb(invoice["order_id"])

            )
            k += 1
    if k==0:
        await message.answer("Hozircha yetkazib berishi kutilayotgan buyurtmalar yo‘q ❌")




    