from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, message
#from koji.plugin import callback

from loader import db
from data.config import ADMINS


from utils.db_api.db_all import Database
from states.buyurtma import PersonalData
#
import asyncio
import sys
from pathlib import Path
import os
from loader import db
print("WORKING DIR:", os.getcwd())
print("❗ Fayl ishga tushdi:", __file__)
# Loyihaning root papkasini topamiz
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print(f"Project root: {project_root}")
from data import config
from utils.db_api.db_all import Database
order_bosh_menu= InlineKeyboardMarkup(
    inline_keyboard=[
    [
        InlineKeyboardButton(text="🍲 Taomlar",callback_data="food_all"),
        InlineKeyboardButton(text="🥤 Ichimliklar",callback_data="drink_cool")
    ]




] )
order_food_menu= InlineKeyboardMarkup(
    inline_keyboard=[
    [
        InlineKeyboardButton(text="🥙 Issiq taomlar va non",callback_data="food_hot_food")
    ],
    [
        InlineKeyboardButton(text="🍔 Fast-food",callback_data="food_fast_food"),
    ],
    [
        InlineKeyboardButton(text="🥗 Salatlar",callback_data="food_salad" ),
    ],
    [
        InlineKeyboardButton(text="🍰 Desert",callback_data="food_dessert")
    ]
] )

async def get_food_menu(callback_data: str) -> InlineKeyboardMarkup:
    # Maqsadga mos mahsulotlarni olish
    if callback_data == "drink_cool":
        fod = await db.get_product(type_of_product="drink")
        censel="censel_d"
    elif callback_data == "food_hot_food":
        fod = await db.get_product(under_type_of_product="hot_food")
        censel = "censel_f"
    elif callback_data == "food_fast_food":
        fod = await db.get_product(under_type_of_product="fast_food")
        censel = "censel_f"
    elif callback_data == "food_salad":
        fod = await db.get_product(under_type_of_product="salad")
        censel = "censel_f"
    elif callback_data == "food_dessert":
        fod = await db.get_product(under_type_of_product="dessert")
        censel = "censel_f"
    else:
        fod = []  # Noto‘g‘ri callback bo‘lsa bo‘sh ro‘yxat

    # Inline keyboard yaratish
    food_menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text=f"🥘 {product['product_name']}-{product['cost']} so'm",
                callback_data=f"{product['product_id']}"
            )] for product in fod
        ] + [[InlineKeyboardButton(text="🔙 Ortga", callback_data="cancel")]]
    )
    return food_menu




order= InlineKeyboardMarkup(
    inline_keyboard=[
    [
        InlineKeyboardButton(text="✅ Buyurtmani tastiqlash",callback_data="✅_tastiqlash")
    ],
    [
        InlineKeyboardButton(text="⬅️ Orqatga",callback_data="⬅️_ortga"),
        InlineKeyboardButton(text="❎ Bekor qilish",callback_data="❎_bekor_qilish")
    ],


],one_time_keyboard=True )

async def get_all_food_menu(callback_data: str) -> InlineKeyboardMarkup:
    products = await db.select_all_products()

    print(products)
    all_food_menu = InlineKeyboardMarkup(
        inline_keyboard=[
                            [InlineKeyboardButton(
                                text=f"{product['product_id']}🥘 {product['product_name']}-{product['cost']} so'm",
                                callback_data=f"p_{int(product['product_id'])}"
                            )] for product in products
                        ]
    )
    return all_food_menu


async def get_all_food_menu_u(callback_data: str) -> InlineKeyboardMarkup:
    products = await db.select_all_products()

    all_food_menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"{i+1}🥘 {product['product_name']} - {product['cost']} so'm",
                    callback_data=f"p_{int(product['product_id'])}"
                )
            ]
            for i, product in enumerate(products)

        ]
    )
    print(callback_data)
    return all_food_menu


review= InlineKeyboardMarkup(
    inline_keyboard=[
    [
        InlineKeyboardButton(text="⭐️",callback_data="1⭐️")],
        [
        InlineKeyboardButton(text="⭐️⭐️ ",callback_data="2⭐️")
        ],
        [
        InlineKeyboardButton(text="⭐️⭐️⭐️",callback_data="3⭐️")],
        [
        InlineKeyboardButton(text="⭐️⭐️⭐️⭐️",callback_data="4⭐️")
        ],
        [
        InlineKeyboardButton(text="⭐️⭐️⭐️⭐️⭐️",callback_data="5⭐️")
    ]
],one_time_keyboard=True)




def order_ready_kb(order_id: int) -> InlineKeyboardMarkup:
    """
    Adminga buyurtma tayyor yoki tayyor emas degan inline keyboard
    """
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Tayyor ✅", callback_data=f"ready:{order_id}"),

            ]
        ]
    )
    return kb


def payment_check_kb(order_id: int) -> InlineKeyboardMarkup:
    """
    5 daqiqadan keyingi payment status uchun inline keyboard
    """
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Yetkazib berish ✅   Toladi ✅", callback_data=f"paid:{order_id}")],[
                InlineKeyboardButton(text="Yetkazib berish ✅ Hali tolamadi ⏳", callback_data=f"not_yet:{order_id}")],[
                InlineKeyboardButton(text="Yetkazib berish ✅ Tolamadi ❌", callback_data=f"not_paid:{order_id}")]

        ]
    )
    return kb
def delivery_check_kb(order_id: int) -> InlineKeyboardMarkup:
    """
    5 daqiqadan keyingi payment status uchun inline keyboard
    """
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Yetkazib berish ✅", callback_data=f"deliver:{order_id}")],[
                InlineKeyboardButton(text="Yetkazib berish ❌", callback_data=f"not_deliver:{order_id}")

            ]
        ]
    )
    return kb




def just_pay_check_kb(order_id: int) -> InlineKeyboardMarkup:
    """
    5 daqiqadan keyingi payment status uchun inline keyboard
    """
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="To'lov tolandi ✅", callback_data=f"deliver:{order_id}")],[
                InlineKeyboardButton(text="To'lov tolanmadi ❌", callback_data=f"not_deliver:{order_id}")

            ]
        ]
    )
    return kb








