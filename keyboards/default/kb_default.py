from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# Tugmalar bosh menyu
#_______________________________________________________________________________________________________________________

bosh_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📝 MENYU"),
            KeyboardButton(text="✅ BUYURTMA"),
            KeyboardButton(text="⚙️ QOLLANMA")

        ],


    ],

    resize_keyboard=True,  # Tugmalar kichikroq bo‘ladi
    #one_time_keyboard=True  # Tugma bosilgach, yo‘qoladi
)
menu_a = ReplyKeyboardMarkup(
    keyboard=[

        [

            KeyboardButton(text="👤 Admin panel"),
            KeyboardButton(text="⬅️ Bosh menyu")
        ],
        [

            KeyboardButton(text="📨 Creater ")
        ],
    ],
resize_keyboard=True,)
menu_u = ReplyKeyboardMarkup(
    keyboard=[

        [

            KeyboardButton(text="👥 User panel"),
            KeyboardButton(text="⬅️ Bosh menyu")
        ],
        [

            KeyboardButton(text="📨 Creater ")
        ],
    ],

    resize_keyboard=True,  # Tugmalar kichikroq bo‘ladi
    #one_time_keyboard=True  # Tugma bosilgach, yo‘qoladi
)

order_menu = ReplyKeyboardMarkup(
    keyboard=[
        [

            KeyboardButton(text="1️⃣-dona"),
            KeyboardButton(text="🛒 Tozalash"),
            KeyboardButton(text="🔢-Koproq")


        ],
        [

            KeyboardButton(text="❇️ Buyurtma berish")

        ],
        [

            KeyboardButton(text="🔝 Ortga"),
            KeyboardButton(text="⛔️ Bekor qolish"),
            KeyboardButton(text="🧾 Savatni korish"),
            KeyboardButton(text="📝 Bosh menyu")
        ],
    ],

    resize_keyboard=True,  # Tugmalar kichikroq bo‘ladi
    #one_time_keyboard=True  # Tugma bosilgach, yo‘qoladi
)

pak_menu = ReplyKeyboardMarkup(
    keyboard=[

        [

            KeyboardButton(text="❇️ Buyurtma berish",)

        ],

        [

            KeyboardButton(text="🔝 Ortga"),
            KeyboardButton(text="⛔️ Bekor qolish"),
            KeyboardButton(text="🧾 Savatni korish"),
            KeyboardButton(text="📝 Bosh menyu")
        ],
    ],

    resize_keyboard=True,  # Tugmalar kichikroq bo‘ladi
    #one_time_keyboard=True  # Tugma bosilgach, yo‘qoladi
)


cence_menu=  ReplyKeyboardMarkup(
    keyboard=[


        [

            KeyboardButton(text="🔝 Orqaga qaytish"),
            KeyboardButton(text="⛔️ Bekor qilish!")

        ],
    ],

    resize_keyboard=True,  # Tugmalar kichikroq bo‘ladi
    one_time_keyboard=True  # Tugma bosilgach, yo‘qoladi
)

bekor_menu=  ReplyKeyboardMarkup(
    keyboard=[


        [

            KeyboardButton(text="🔝 Orqaga qaytish"),
            KeyboardButton(text="🛒 Savatni tozalash")

        ],
    ],

    resize_keyboard=True,  # Tugmalar kichikroq bo‘ladi
    one_time_keyboard=True  # Tugma bosilgach, yo‘qoladi
)

phone_request_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)],
        [KeyboardButton(text="⬅️ Ortga")]
    ],
    resize_keyboard=True
)

yakunlash_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📦 O'zim tolayman"),KeyboardButton(text="🛵 Kuryer orqali")],
        [KeyboardButton(text="💳 Click all (product+delivery)")],
        [KeyboardButton(text="⬅️ Ortga"),KeyboardButton(text="🔂 Nomer")]
    ],
    resize_keyboard=True)
    #one_time_keyboard=True)  # Tugma bosilgach, yo‘qoladi)

user_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="My orders"), KeyboardButton(text="My oder ID")],

        [ KeyboardButton(text="Qollanma"), KeyboardButton(text="⏪_Orqaga")]
    ],
    resize_keyboard=True
)




admin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="All orders"), KeyboardButton(text="Order ID"), KeyboardButton(text="Clear orders")],
        [KeyboardButton(text="Add Product"), KeyboardButton(text="All menu"), KeyboardButton(text="Delate product")],
        [KeyboardButton(text="Users"), KeyboardButton(text="🧾 Invoices"), KeyboardButton(text="🌌 Add photo") ], #KeyboardButton(text="Turn (off-on) bot")
        [KeyboardButton(text="All reviews"),KeyboardButton(text="Delete review"),KeyboardButton(text="⬅️_Orqaga") ]
    ],
    resize_keyboard=True
)

back_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="⬅️_Ortga")]],
    resize_keyboard=True
)
back_kb_u = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="↩️_Orqaga")]],
    resize_keyboard=True
)

confirm_clear_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Yes, clear"), KeyboardButton(text="Cancel")]],
    resize_keyboard=True
)

# For Add Product flow
measurement_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="dona"), KeyboardButton(text="bir-pors"), KeyboardButton(text="1 kg")],
        [KeyboardButton(text="⬅️_Ortga")]
    ],
    resize_keyboard=True
)

type_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="food"), KeyboardButton(text="drink")],
        [KeyboardButton(text="⬅️_Ortga")]
    ],
    resize_keyboard=True
)

under_food_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="hot food"), KeyboardButton(text="fast food"), KeyboardButton(text="salat")],
        [KeyboardButton(text="dessert"), KeyboardButton(text="⬅️_Ortga")]
    ],
    resize_keyboard=True
)

turn_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Turn off"), KeyboardButton(text="Turn on")],
        [KeyboardButton(text="⬅️_Ortga")]
    ],
    resize_keyboard=True
)

del_menu=ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Delete"), KeyboardButton(text="⬅️_Ortga")]
    ], resize_keyboard=True)

review_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🗣 Add review")],
        [KeyboardButton(text="↖️_Ortga"), KeyboardButton(text="⬅️ Bosh menyu")]
    ],
    resize_keyboard=True
)
review_kb_1 = ReplyKeyboardMarkup(
    keyboard=[
                [KeyboardButton(text="↖️_Ortga"), KeyboardButton(text="⬅️ Bosh menyu")]
    ],
    resize_keyboard=True
)
review_kb_2 = ReplyKeyboardMarkup(
    keyboard=[
                [KeyboardButton(text="🗣 Load review")],
                [KeyboardButton(text="↖️_Ortga"), KeyboardButton(text="⬅️ Bosh menyu")]
    ],
    resize_keyboard=True
)
review_kb_3 = ReplyKeyboardMarkup(
    keyboard=[
                [KeyboardButton(text="🗣 Load review"),KeyboardButton(text="🌃 Add media")],
                [KeyboardButton(text="↖️_Ortga"), KeyboardButton(text="⬅️ Bosh menyu")]
    ],
    resize_keyboard=True
)
invoices = ReplyKeyboardMarkup(
    keyboard=[
                [KeyboardButton(text="🕘 Buyurtmalar (tayyor)")],
                [KeyboardButton(text="💱 Tolov kutilmoqda ()")],
                [KeyboardButton(text="🛵 Kuryer ")],
                [KeyboardButton(text="⏪ Cancel")]
    ],
    resize_keyboard=True
)

confirm_1_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Yes")],
        [KeyboardButton(text="Cancel")]
    ],
    resize_keyboard=True
)

confirm_2_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="YES, I AM SURE")],
        [KeyboardButton(text="Cancel")]
    ],
    resize_keyboard=True
)