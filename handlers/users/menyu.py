from aiogram import Router, F,types
from aiogram.enums import ContentType
from aiogram.filters import StateFilter
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import logging
from loader import db
from data.config import ADMINS
from keyboards.default.kb_default import (
    bosh_menu,
    review_kb,
    review_kb_1,
    review_kb_2,
    review_kb_3)
from keyboards.inline.kb_inl_prod import get_all_food_menu, get_all_food_menu_u, review
from states.review import MenuReviewsState
from aiogram.types import (
    InputMediaAudio,
    InputMediaPhoto,
    InputMediaVideo,
    InputMediaAnimation,
    InputMediaDocument  )

logger = logging.getLogger(__name__)
router = Router()
k=1
# ===========================
# Ortga tugmasi
# ===========================
BACK_TEXT = "↖️_Ortga"

@router.message(F.text == BACK_TEXT)
async def go_back(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(MenuReviewsState.menu)
    menu = await get_all_food_menu("none")
    await message.answer("❗ Bekor qilindi. ", reply_markup=bosh_menu)
    await message.answer(" Menyu", reply_markup=menu)

# ===========================
# MENYU HANDLER
# ===========================
@router.message(F.text == "📝 MENYU")
async def menyu(message: Message, state: FSMContext):
    user = message.from_user
    await state.clear()
    await state.set_state(MenuReviewsState.menu)
    await state.update_data(product_review={},media_list={})

    await db.create_table_review()
    #await db.create_table_review_media()


    if user.id in ADMINS:
        try:
            menu = await get_all_food_menu("none")
            await message.answer("Menyu (Admin)", reply_markup=menu)
        except Exception as e:
            logger.error(f"Admin panel error: {e}")
            await message.answer("❌ Xatolik yuz berdi!")
    else:
        try:
            menu = await get_all_food_menu_u("none")
            await message.answer("Menyu", reply_markup=menu)
        except Exception as e:
            logger.error(f"User menu error: {e}")
            await message.answer("❌ Xatolik yuz berdi!")

# ===========================
# PRODUCT CALLBACK
# ===========================
@router.callback_query(StateFilter(MenuReviewsState.menu), F.data.startswith("p_"))
async def handle_product_menu(call: CallbackQuery, state: FSMContext):
    try:
        product_id = int(call.data.split("_")[1])
        product = await db.get_product(product_id=product_id)

        p_name = product[0]["product_name"]
        photo = product[0]["product_photo"]  # Bu file_id bo'lishi kerak
        await state.update_data(product_review={
            "product_id": product_id,
            "product_name": p_name,
            "user_id": call.from_user.id,
            "user_name": call.from_user.full_name
        })

        reviews = await db.select_all_review_by_p_id(product_id)
        mark = 0
        mark_n = 0
        reyting = 0.0  # placeholder
        if photo:
            # Telegram photo file_id bo'lsa yoki document file_id bo'lsa
            try:
                # Avval photo sifatida yuborishga harakat qilamiz
                await call.message.answer_photo(
                    photo=photo,
                    caption=f"{p_name}, {reyting} ⭐️",
                    reply_markup=review_kb
                )
            except:
                # Agar photo sifatida yuborolmasa, document sifatida yuboramiz
                await call.message.answer_document(
                    document=photo,
                    caption=f"{p_name}, {reyting} ⭐️",
                    reply_markup=review_kb
                )
        else:
            await call.message.answer(
                f"{p_name}",
                reply_markup=review_kb
            )

        # 🔹 2. Agar review bo‘lmasa
        if not reviews:
            await call.message.answer("Hozircha izohlar yo‘q")
            return

        # 🔹 3. Reviewlar
        for r in reviews:
            # mark += r["review_mark"]
            # mark_n += 1
            mark += r["review_mark"] or 0
            mark_n += 1 if r["review_mark"] is not None else 0

            review_text = (
                f"Izoh No: {r['review_id']}\n"
                f"{r['user_name']}: {r['review_text']}\n"
                f"Baho: {r['review_mark']} ⭐️\n"
                f"{r['created_at']}"
            )

            media_for_review = await db.get_media(
                review_id=r["review_id"],
                telegram_id=r["telegram_id"]
            )

            # 🔹 4. Agar media bo‘lsa
            if media_for_review:
                album = []

                for media in media_for_review:
                    if media["media_type"] == "photo":
                        album.append(InputMediaPhoto(media=media["file_id"]))
                    elif media["media_type"] == "video":
                        album.append(InputMediaVideo(media=media["file_id"]))
                    elif media["media_type"] == "document":
                        album.append(InputMediaDocument(media=media["file_id"]))

                if album:
                    album[0].caption = review_text
                    await call.message.answer_media_group(media=album)
                else:
                    await call.message.answer(review_text)
            else:
                await call.message.answer(review_text)

        # 🔹 5. Yakuniy reyting
        reyting = round(mark / mark_n, 1)
        await call.message.answer(f"📊 O‘rtacha baho: {reyting} ⭐️")

        await call.answer()

    except Exception as e:
        logger.error(f"Product callback error: {e}")
        await call.answer("Xatolik yuz berdi", show_alert=True)


# ===========================
# ADD REVIEW HANDLER
# ===========================
@router.message(F.text == "🗣 Add review")
async def add_review(message: Message, state: FSMContext):

    data = await state.get_data()
    tmr = data.get("product_review")


    #tmr_media=data.get('media_list',{})

    if not tmr:
        return await message.answer("❗ Avval mahsulotni tanlang!")

    product_id = tmr.get("product_id")
    prod = await db.get_product(product_id=product_id)
    user_id = message.from_user.id
    p_name = prod[0]["product_name"]
    p_type = prod[0]["type_of_product"]

    all_or = await db.select_all_order_pac_id(user_id)
    orde = "".join([o["in_pak"] for o in all_or])

    if p_name in orde:
        if p_type != "drink":
            await state.set_state(MenuReviewsState.writing_text)
            await message.answer(f"🗣 {p_name} haqida o'z fikringizni yozing:", reply_markup=review_kb_1)
            return None
        else:
            await message.answer("Kechirasiz, ichimliklar uchun izoh qoldirib bo‘lmaydi.")
            return None
    else:
        await message.answer(f"({p_name})❗ Bu mahsulotni xarid qilmagansiz!")
        return None


# ===========================
# REVIEW MATNI HANDLER
# ===========================
@router.message(StateFilter(MenuReviewsState.writing_text))
async def add_review_text(message: Message, state: FSMContext):
    text = message.text.strip()

    if not text:
        return await message.answer("❗ Review bo‘sh bo‘lishi mumkin emas.")
    if text.isdigit():
        return await message.answer("❗ Review matni son bo‘lishi mumkin emas.")

    data = await state.get_data()
    tmr = data.get("product_review", {})
    tmr["review_text"] = text
    await state.update_data(product_review=tmr)

    user = message.from_user.full_name
    await message.answer(f"Sizning {tmr['product_name']} haqidagi fikringiz yozib olindi", reply_markup=review_kb_3)
    await message.answer(f"{user}:\n=> {text}\n\nIltimos mahsulotni 1 dan 5 ⭐️ gacha baholang", reply_markup=review)
    await state.set_state(MenuReviewsState.giving_mark)
    return None


# ===========================
# LOAD REVIEW HANDLER
# ===========================
@router.message(F.text == "🗣 Load review")
async def load_review(message: Message, state: FSMContext):
    data = await state.get_data()

    tmr = data.get("product_review", {})
    media = data.get("media_list", {})

    if "review_text" not in tmr:
        return await message.answer("❗ Avval izoh yozing!")

    # ⭐ Bahoni tekshiramiz (ixtiyoriy)
    review_mark = tmr.get("review_mark")

    # 1️⃣ Review yaratamiz
    rev = await db.add_review(
        user_name=tmr["user_name"],
        telegram_id=tmr["user_id"],
        product_id=tmr["product_id"],
        product_name=tmr["product_name"],
        review_text=tmr["review_text"],
        review_mark=review_mark  # None bo‘lishi mumkin
    )

    # 2️⃣ Media bo‘lsa — saqlaymiz
    if media:
        await db.create_table_review_media()
        for media_type, items in media.items():
            for file_id in items:
                await db.add_media(
                    telegram_id=tmr["user_id"],
                    review_id=rev["review_id"],
                    file_id=file_id,
                    media_type=media_type
                )

    # 3️⃣ Xabarlar
    caption = (
        f"📝 Yangi izoh\n\n"
        f"📦 Mahsulot: {tmr['product_name']}\n"
        f"⭐ Baho: {review_mark if review_mark else 'Yo‘q'}\n"
        f"💬 Izoh:\n{tmr['review_text']}\n"
        f"🆔 Review ID: {rev['review_id']}"
    )

    def build_media_group(media_list: dict, caption: str = None):
        album =[]

        for photo in media_list.get("photo", []):
            album.append(InputMediaPhoto(media=photo))

        for video in media_list.get("video", []):
            album.append(InputMediaVideo(media=video))

        for gif in media_list.get("gif", []):
            album.append(InputMediaAnimation(media=gif))

        for doc in media_list.get("document", []):
            album.append(InputMediaDocument(media=doc))

           # album.append(InputMediaDocument(media=doc))  # document bilan alohida yuboriladi

        if album and caption:
            album[0].caption = caption

        return album

    data = await state.get_data()
    #tmr = data.get("product_review", {})
    media_list = data.get("media_list", {})  # shu yerda olasiz
    #review_id = data.get("review_id")

    album = build_media_group(media, caption)
    photos_and_videos = [m for m in album if not isinstance(m, InputMediaDocument)]
    documents = media_list.get("document", [])

    if photos_and_videos:
        await message.answer_media_group(photos_and_videos)

    for doc in documents:
        await message.answer_document(doc)

    if album:
        await message.answer_media_group(album)
        await message.bot.send_media_group(ADMINS[0], album)
    else:
        await message.answer(caption)
        await message.bot.send_message(ADMINS[0], caption)

    await message.answer("✅ Izoh yuklandi", reply_markup=bosh_menu)
    await state.clear()
    return None


# ===========================
#  🌃 Add media
# ===========================

@router.message(F.text == "🌃 Add media")
async def load_review(message: Message, state: FSMContext):
    await message.delete()
    await state.set_state(MenuReviewsState.add_media)


    # Media list ni state ichida initsializatsiya qilish
    await state.update_data(media_list={
        "photo": [],
        "video": [],
        "gif": [],
        "document":[]
    })
    # data = await state.get_data()
    # media_list = data.get('media_list', {})

    await message.answer(
        'Izohga Media qoshish uchun bir yoki bir necta Rasm yoki media jonating',
        reply_markup=review_kb_2
    )


@router.message(MenuReviewsState.add_media, F.photo |
    (F.document.mime_type.startswith("image/")))
async def handle_photo(message: Message, state: FSMContext):
    if message.photo:
        data = await state.get_data()
        photo_id = message.photo[-1].file_id
        media_list = data.get("media_list", {"photo": [], "video": [], "gif": [],"document": []})
        media_list["photo"].append(photo_id)
        await message.reply(
            f"✅ Rasm qo'shildi! Jami rasmlar: {len(media_list['photo'])}\n\n"
            "Yana media qo'shishingiz yoki «🗣 Load review» tugmasini bosishingiz mumkin.",
            reply_markup=review_kb_2
        )
        print(f"235 media_list: {media_list}")

    elif message.document and message.document.mime_type.startswith("image/"):
        data = await state.get_data()
        photo_id = message.document.file_id
        media_list = data.get("media_list", {"photo": [], "video": [], "gif": [],"document":[]})
        media_list["document"].append(photo_id)
        await message.reply(
            f"✅ Rasm qo'shildi! Jami rasmlar: {len(media_list['document'])}\n\n"
            "Yana media qo'shishingiz yoki «🗣 Load review» tugmasini bosishingiz mumkin.",
            reply_markup=review_kb_2,
        )

        print(f'248 media_list: {media_list}')
    await message.answer(
        "Iltimos mahsulotni 1 dan 5 ⭐️ gacha baholang",
        reply_markup=review
    )

    await state.set_state(MenuReviewsState.giving_mark)

    # Yangilangan ma'lumotni state ga saqlash


@router.message(MenuReviewsState.add_media, F.video)
async def handle_video(message: Message, state: FSMContext):
    video_id = message.video.file_id
    data = await state.get_data()
    media_list = data.get("media_list", {"photo": [], "video": [], "gif": [],"document":[]})
    media_list["video"].append(video_id)
    await state.update_data(media_list=media_list)
    await message.reply(
        f"✅ Video qo'shildi! Jami videolar: {len(media_list['video'])}\n\n"
        "Yana media qo'shishingiz yoki «🗣 Load review» tugmasini bosishingiz mumkin.",
        reply_markup=review_kb_2
    )
    print(f'265 media_list: {media_list}')


@router.message(MenuReviewsState.add_media, F.animation)
async def handle_gif(message: Message, state: FSMContext):
    animation_id = message.animation.file_id
    data = await state.get_data()
    media_list = data.get("media_list", {"photo": [], "video": [], "gif": [],"document":[]})
    media_list["gif"].append(animation_id)
    await state.update_data(media_list=media_list)
    await message.reply(
        f"✅ GIF qo'shildi! Jami GIFlar: {len(media_list['gif'])}\n\n"
        "Yana media qo'shishingiz yoki «🗣 Load review» tugmasini bosishingiz mumkin.",
        reply_markup=review_kb_2
    )
    print(f'280 media_list: {media_list}')
@router.message(MenuReviewsState.add_media, F.document)
async def handle_document(message: Message, state: FSMContext):
    document_id = message.document.file_id
    data = await state.get_data()
    media_list = data.get("media_list", {"photo": [], "video": [], "gif": [],"document":[]})
    media_list["gif"].append(document_id)
    await state.update_data(media_list=media_list)
    await message.reply(
        f"✅ GIF qo'shildi! Jami GIFlar: {len(media_list['document'])}\n\n"
        "Yana media qo'shishingiz yoki «🗣 Load review» tugmasini bosishingiz mumkin.",
        reply_markup=review_kb_2
    )
    print(f'280 media_list: {media_list}')



@router.message(MenuReviewsState.add_media, F.text)
async def block_text(message: Message, state: FSMContext):
    if message.text not in ["🗣 Load review", "↖️_Ortga", "⬅️ Bosh menyu"]:
        data = await state.get_data()
        media_list = data.get("media_list", {"photo": [], "video": [], "gif": [],"document":[]})

        total_media = sum(len(v) for v in media_list.values())

        await message.reply(
            f"❗️Faqat rasm, video, gif yoki albom yuboring.\n\n"
            f"📊 Hozirda: {total_media} ta media yuklangan\n\n"
            "❌ Bekor qilish uchun «↖️_Ortga» bosing.\n"
            "📝 Rasmlarsiz izoh uchun «🗣 Load review» ni bosing.",
            reply_markup=review_kb_2)
        print('298 Total_media>>>',total_media)


# ===========================
# STAR RATING HANDLER
# ===========================
@router.callback_query(StateFilter(MenuReviewsState.giving_mark))
async def callback_query_review(call: CallbackQuery, state: FSMContext):
    mark = {"1⭐️": 1, "2⭐️": 2, "3⭐️": 3, "4⭐️": 4, "5⭐️": 5}.get(call.data)
    if not mark:
        return await call.answer("❗ Noto‘g‘ri baho", show_alert=True)

    data = await state.get_data()
    tmr = data.get("product_review", {})
    tmr["review_mark"] = mark
    await state.update_data(product_review=tmr)

    await call.message.answer(
        f"⭐ Baho saqlandi: {mark}\n"
        "🗣 Endi «Load review» bosishingiz mumkin",
        reply_markup=review_kb_2
    )
    return None




