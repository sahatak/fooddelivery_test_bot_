import logging
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart
from loader import db
from data.config import ADMINS
from utils.db_api.db_all import Database  # ✅ PostgreSQL
from keyboards.default.kb_default import bosh_menu

logger = logging.getLogger(__name__)

router = Router()



@router.message(CommandStart())
async def bot_start(message: Message):
    """
    /start komandasi handleri
    """
    user = message.from_user
    print(f"🔑 ADMINS: {ADMINS}")
    print(f"👤 User ID: {user.id}")
    print(user)

    # Admin tekshiruvi
    if user.id in ADMINS:
        try:
            await db.add_user(  # ✅ await
                full_name=user.full_name,
                username=user.username,
                telegram_id=user.id
            )
            logger.info(f"User added: {user.id} - {user.full_name}")

            users = await db.select_all_users()  # ✅ await
            count = await db.count_users()  # ✅ await

            text = f"👨‍💼 Admin Panel\n\n"
            text += f"📊 Statistika:\n"
            text += f"Jami: {count} ta foydalanuvchi\n\n"
            text += f"📋 So'nggi 10 ta foydalanuvchi:\n"

            for i, user_row in enumerate(users[-10:], 1):
                text += f"{i}. {user_row['full_name']} (ID: {user_row['telegram_id']})\n"

            await message.answer(f"Salom, admin {user.first_name}!\n{text}", reply_markup=bosh_menu)

        except Exception as e:
            logger.error(f"Admin panel error: {e}")
            await message.answer("❌ Xatolik yuz berdi!")
    else:
        try:
            await db.add_user(  # ✅ await
                full_name=user.full_name,
                username=user.username,
                telegram_id=user.id
            )
            logger.info(f"User added: {user.id} - {user.full_name}")
        except Exception as e:
            logger.error(f"Error adding user: {e}")

        await message.answer(
            f"👋 Salom, {user.full_name}!\n"
            f"Men ishga tayyorman 🚀",
            reply_markup = bosh_menu
        )


