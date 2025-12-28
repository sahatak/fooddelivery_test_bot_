import asyncio
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from loader import db, bot
from keyboards.inline.kb_inl_prod import order_ready_kb, payment_check_kb


router = Router()
@router.message(F.text=="🧾 Invoices")
async def invoice_menyu(message: Message, state: FSMContext):
    await state.clear()
    await message.delete()




async def watch_unpaid_invoices(admin_id: int):
    """ Har 25 minutda Adminga buyurmalar haqida malumot jonatadi"""
    emoji = {"0":"0️⃣","1":"1️⃣","2":"2️⃣","3":"3️⃣","4":"4️⃣",
             "5":"5️⃣","6":"6️⃣","7":"7️⃣","8":"8️⃣","9":"9️⃣"}

    while True:
        readies_text=""
        k=1
        readies = await db.get_not_readies()
        if readies:
            for inv in readies:
                num = "".join(emoji[d] for d in str(inv["order_id"]))
                ready = (
                    f"{k}.🛵 {num} Yetkazib berish kutilmoqda \n"
                    f"👤 {inv['user_name']}\n"
                    f"📞 {inv['phone']}, 💰 Summa: {inv['total_cost']} so'm\n"
                    f"✅ Holati: {inv['order_status']} , {inv['delivery_status']}\n"
                    f"💳 Tolov holati: {inv['payment_status']}, Turi: {inv['payment_method']}\n")
                readies_text += ready
                k += 1
        else:
            readies_text="Mavjud emas"

        invoices_text = ""
        n=1
        invoices = await db.get_unpaid_invoices()
        if invoices:
            for inv in invoices:
                num = "".join(emoji[d] for d in str(inv["order_id"]))
                invoice = (
                    f"{n}.🛵 {num} Yetkazib berish kutilmoqda \n"
                    f"👤 {inv['user_name']}\n"
                    f"📞 {inv['phone']}, 💰 Summa: {inv['total_cost']} so'm\n"
                    f"✅ Holati: {inv['order_status']} , {inv['delivery_status']}\n"
                    f"💳 Tolov holati: {inv['payment_status']}, Turi: {inv['payment_method']}\n")
                invoices_text += invoice
                n += 1
        else:
            invoices_text = "Mavjud emas"

        deliveries_text = ""
        m=1
        deliveries  = await db.get_unpaid_invoices()
        if deliveries:
            for inv in deliveries:
                num = "".join(emoji[d] for d in str(inv["order_id"]))
                delivery = (
                    f"{m}.🛵 {num} Yetkazib berish kutilmoqda \n"
                    f"👤 {inv['user_name']}\n"
                    f"📞 {inv['phone']}, 💰 Summa: {inv['total_cost']} so'm\n"
                    f"✅ Holati: {inv['order_status']} , {inv['delivery_status']}\n"
                    f"💳 Tolov holati: {inv['payment_status']}, Turi: {inv['payment_method']}\n")
                deliveries_text += delivery
                m += 1
        else:
            deliveries_text = "Mavjud emas"

        await bot.send_message(admin_id,
                f"Tayyorlanishu kutilayotgan buyurtmalar soni: {len(readies)}\n"
                f"{readies_text}\n")
        await bot.send_message(admin_id,
                               f"Tolovi kutilayotgan buyurtmalar soni: {len(invoices)}\n"
                               f"{invoices_text}\n")
        await bot.send_message(admin_id,
                               f"Yetkazib berishi kutilayotgan buyurtmalar soni: {len(deliveries)}\n"
                               f"{deliveries_text}\n")
        await bot.send_message(admin_id,"Malumot uchun (Admin panel) => (Invoice)ga oting")
        #await db.mark_notified(inv["order_id"])  # 🔴 MUHIM
        await asyncio.sleep(1500)












