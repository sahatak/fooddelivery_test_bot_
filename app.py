import asyncio
from loader import dp, bot,db
from handlers.errors import error_handler
from utils.notify_admins import on_startup_notify
from utils.set_bot_commands import set_default_commands
from handlers.users import help, start, echo, menyu,orders,admin,chek_invoice_table
from handlers.users.chek_invoice_table import watch_unpaid_invoices
from data.config import ADMINS

async def on_startup(dispatcher):
    # Birlamchi komandalar (/start va /help)
    await set_default_commands(dispatcher)
    # Bot ishga tushgani haqida adminga xabar berish
    await on_startup_notify(dispatcher)
    await db.create()
    await db.create_table_products()
    await db.create_table_invoice()
    await db.create_table_order_pak()
    await db.create_table_orders()
    ADMIN_ID=ADMINS[0]
    asyncio.create_task(watch_unpaid_invoices(ADMIN_ID))
    try:
        await db.create_table_users()
    except Exception as err:
        print(err)


async def main():
    # Routerlarni ulaymiz
    dp.include_router(start.router)
    dp.include_router(help.router)
    dp.include_router(admin.router)
    dp.include_router(menyu.router)
    dp.include_router(orders.router)
    dp.include_router(echo.router)

    # Startup eventini ishga tushirish
    await on_startup(bot)

    # Botni ishga tushirish
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
