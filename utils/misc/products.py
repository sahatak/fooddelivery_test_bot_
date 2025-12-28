import asyncio
import sys
from pathlib import Path
import os
#from loader import db
print("WORKING DIR:", os.getcwd())
print("❗ Fayl ishga tushdi:", __file__)
# Loyihaning root papkasini topamiz
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print(f"Project root: {project_root}")
from data import config
from utils.db_api.db_all import Database

# Config ma'lumotlarini tekshiramiz
print("\n🔍 Config ma'lumotlari:")
print(f"DB_USER: {config.DB_USER}")
print(f"DB_PASS: {config.DB_PASS}")
print(f"DB_HOST: {config.DB_HOST}")
print(f"DB_PORT: {config.DB_PORT}")
print(f"DB_NAME: {config.DB_NAME}")
print()






#=======================================================================================================================
async def test_p():
    print("🚀 Database testini boshlaymiz...")
    db = Database()

    try:

        await db.create()
        print("✅ Database ga ulanish muvaffaqiyatli!")
        #await db.drop_products()

        print("📝 Users jadvalini yaratamiz...")
        await db.create_table_products()
        print("✅ Jadval yaratildi!")

        print("👥 Foydalanuvchilarni qo'shamiz...")
        #print(await db.select_all_products(), "___1___")

        #await db.delete_product()
        #print(await db.select_all_products(), "___2___")
        # __Food__(Fast_foods)__________________________________________________________________________________________
        await db.add_product("Non ", 4000, "1-dona", "food", "hot_food")
        await db.add_product("Lavash oddiy", 25000,"1-dona","food","fast_food")
        await db.add_product("Lavash zakaz", 30000, "1-dona", "food", "fast_food")
        await db.add_product("Lavash qazi", 35000, "1-dona", "food", "fast_food")
        await db.add_product("Lavash kingsize", 45000, "1-dona", "food", "fast_food")
        await db.add_product("Gamburger oddiy", 25000, "1-dona", "food", "fast_food")
        await db.add_product("Gamburger zakaz", 30000, "1-dona", "food", "fast_food")
        await db.add_product("Gamburger chiseboom", 35000, "1-dona", "food", "fast_food")
        await db.add_product("Gamburger mak", 25000, "1-dona", "food", "fast_food")
        await db.add_product("Lavash oddiy", 25000, "1-dona", "food", "fast_food")
        await db.add_product("Hot-dog oddiy", 18000, "1-dona", "food", "fast_food")
        await db.add_product("Hot-dog zakaz", 24000, "1-dona", "food", "fast_food")
        await db.add_product("Hot-dog qiyma", 33000, "1-dona", "food", "fast_food")
        await db.add_product("Hot-dog mak", 25000, "1-dona", "food", "fast_food")
        await db.add_product("Pitsa oddiy", 35000, "1-dona", "food", "fast_food")
        await db.add_product("Pitsa zakaznoy", 45000, "1-dona", "food", "fast_food")
        await db.add_product("Pitsa papironi-boom", 45000, "1-dona", "food", "fast_food")
        await db.add_product("Pitsa antiqa", 55000, "1-dona", "food", "fast_food")
        await db.add_product("Gril kichik", 35000, "1-dona", "food", "fast_food")
        await db.add_product("Gril orta", 45000, "1-dona", "food", "fast_food")
        await db.add_product("Gril katta", 55000, "1-dona", "food", "fast_food")
        await db.add_product("Gril yarimta", 23000, "1-dona", "food", "fast_food")
        await db.add_product("KFS oddiy", 30000, "400 gram", "food", "fast_food")
        await db.add_product("KFS oddiy", 65000, "kg", "food", "fast_food")
        await db.add_product("KFS oyoqchalar", 35000, "400 gram", "food", "fast_food")
        await db.add_product("KFS oyoqchalar", 70000, "kg", "food", "fast_food")
        # __Food__(Hot_foods)___________________________________________________________________________________________
        await db.add_product("Shashlik qiyma", 17000, "1-dona", "food", "hot_food")
        await db.add_product("Shashlik qiyma zakaz", 19000, "1-dona", "food", "hot_food")
        await db.add_product("Shashlik kuskovoy", 19000, "1-dona", "food", "hot_food")
        await db.add_product("Shashlik kuskovoy yog'siz", 20000, "1-dona", "food", "hot_food")
        await db.add_product("Somsa kartoshka", 5000, "1-dona", "food", "hot_food")
        await db.add_product("Somsa qovoq", 5000, "1-dona", "food", "hot_food")
        await db.add_product("Somsa go'shtlik", 10000, "1-dona", "food", "hot_food")
        await db.add_product("Somsa 'kosa'", 25000, "1-dona", "food", "hot_food")
        await db.add_product("Manti", 20000, "1-pors", "food", "hot_food")
        await db.add_product("Gumma kartoshka", 3000, "1-dona", "food", "hot_food")
        await db.add_product("Gumma go'shtlik", 5000, "1-dona", "food", "hot_food")
        await db.add_product("Osh (palov)", 20000, "1-pors", "food", "hot_food")
        await db.add_product("Osh (palov) zakaz", 22000, "1-pors", "food", "hot_food")
        await db.add_product("Osh (palov) to'y oshi", 22000, "1-pors", "food", "hot_food")
        await db.add_product("Qotirma", 25000, "1-pors", "food", "hot_food")
        await db.add_product("Lag'mon", 20000, "1-pors", "food", "hot_food")
        await db.add_product("Qozon-kabob", 22000, "1-pors", "food", "hot_food")
        await db.add_product("Shorva mol go'shti", 20000, "1-pors", "food", "hot_food")
        await db.add_product("Shorva qo'y go'shti", 23000, "1-pors", "food", "hot_food")
        await db.add_product("Brizol", 25000, "1-pors", "food", "hot_food")
        await db.add_product("Masatava",18000, "1-pors", "food", "hot_food")
        await db.add_product("Chuchvara", 20000, "1-pors", "food", "hot_food")
        # __Food__(Salads)_______________________________________________________________________________________________
        await db.add_product("Svejiy", 10000, "1-dona", "food", "salad")
        await db.add_product("Asarti", 10000, "1-dona", "food", "salad")
        await db.add_product("Chamchi", 5000, "1-dona", "food", "salad")
        await db.add_product("Qatiq", 6000, "1-dona", "food", "salad")
        await db.add_product("Suzma", 6000, "1-dona", "food", "salad")
        # __Food__(Desserts)___________________________________________________________________________________________
        await db.add_product("Pirojennoye SHASHKI", 16000, "1-bolagi", "food", "dessert")
        await db.add_product("GOLD torti", 16000, "1-bolagi", "food", "dessert")
        await db.add_product("Pirojennoye Sgushenka ", 16000, "1-bolagi", "food", "dessert")
        await db.add_product("Projennaya Sunduchok", 16000, "1dona", "food", "dessert")
        await db.add_product("Projennaya Sunduchok", 16000, "1dona", "food", "dessert")
        #__Drinks_(Cool)______________________________________________________________________________________________________
        await db.add_product("Cola 1.5 L", 15000, "1-dona", "drink", "cool")
        await db.add_product("Cola 1 L", 10000, "1-dona", "drink", "cool")
        await db.add_product("Cola 0.5 L", 8000, "1-dona", "drink", "cool")
        await db.add_product("Fnta 1.5 L", 15000, "1-dona", "drink", "cool")
        await db.add_product("Fnta 1 L", 10000, "1-dona", "drink", "cool")
        await db.add_product("Fnta 0.5 L", 8000, "1-dona", "drink", "cool")
        await db.add_product("Pepsi 1.5 L", 15000, "1-dona", "drink", "cool")
        await db.add_product("Pepsi 1 L", 10000, "1-dona", "drink", "cool")
        await db.add_product("Pepsi 0.5 L", 8000, "1-dona", "drink", "cool")
        await db.add_product("Oddiy suv 1.5 L", 6000, "1-dona", "drink", "cool")
        await db.add_product("Gazlangan suv 1.5 L", 6000, "1-dona", "drink", "cool")
        await db.add_product("Oddiy suv 1 L", 4000, "1-dona", "drink", "cool")
        await db.add_product("Gazlangan suv 1 L", 4000, "1-dona", "drink", "cool")
        await db.add_product("Oddiy suv 0.5 L", 2000, "1-dona", "drink", "cool")
        await db.add_product("Gazlangan suv 0.5 L", 3000, "1-dona", "drink", "cool")
        await db.add_product("Sok 1 L", 12000, "1-dona", "drink", "cool")
        await db.add_product("Sok 1.5 L", 14000, "1-dona", "drink", "cool")
        await db.add_product("AYS tee 1.5 L", 12000, "1-dona", "drink", "cool")
        await db.add_product("Coffe ssaboy", 8000, "1-dona", "drink", "cool")

        # await db.add_user("olim", "olim223", 12341123)
        # await db.add_user("Test1", "test1", 131231)
        # await db.add_user("Test2", "test2", 23324234)
        # await db.add_user("John", "JohnDoe", 4388229)
        print("✅ Foydalanuvchilar qo'shildi!")
        #print(await db.select_all_products(), "___3___")
        fod =await db.get_product(type_of_product="food")
        print(type(fod),"<<<<<")
        print(type(fod)==list)
        print(fod)
        print("888888888888888888888888",fod)
        for product in fod:
            print(f"{product['product_id']}.>>> {product['product_name']}_____{product['measurement']}_: narhi => {product['cost']} so'm  (🥘 {product['under_type_of_product']})")
        #print(fod)
        fod = await db.get_product(type_of_product="drink")
        print("888888888888888888888888", fod)
        for product in fod:
            print(f"{product['product_id']}.>>> {product['product_name']}_____{product['measurement']}_: narhi => {product['cost']} so'm  (🥘 {product['under_type_of_product']})")

        fod = await db.get_product(under_type_of_product="fast_food")
        print("888888888888888888888888", fod)
        for product in fod:
            print(
                f"{product['product_id']}.>>> {product['product_name']}_____{product['measurement']}_: narhi => {product['cost']} so'm  (🥘 {product['under_type_of_product']})")
        # print(fod)
        fod = await db.get_product(under_type_of_product="hot_food")
        print("888888888888888888888888", fod)
        for product in fod:
            print(
                f"{product['product_id']}.>>> {product['product_name']}_____{product['measurement']}_: narhi => {product['cost']} so'm  (🥘 {product['under_type_of_product']})")

        fod = await db.get_product(under_type_of_product="salad")
        print("888888888888888888888888", fod)
        for product in fod:
            print(
                f"{product['product_id']}.>>> {product['product_name']}_____{product['measurement']}_: narhi => {product['cost']} so'm  (🥘 {product['under_type_of_product']})")
        # print(fod)
        fod = await db.get_product(under_type_of_product="dessert")
        print("888888888888888888888888", fod)
        for product in fod:
            print(
                f"{product['product_id']}.>>> {product['product_name']}_____{product['measurement']}_: narhi => {product['cost']} so'm  (🥘 {product['under_type_of_product']})")

        products = await db.select_all_products()
        print(f"\n📋 Barcha productlar ({len(products)} ta):")
        for product in products:
            print(f"{product['product_id']}.>>> {product['product_name']}_____{product ['measurement']}_: narhi => {product['cost']} so'm  (🥘 {product['under_type_of_product']})")




        # user = await db.select_user(id=5)
        # print(f"\n🔍 ID=5 foydalanuvchi: {user}")
        #
        # await db.pool.close()
        # print("\n✅ Test muvaffaqiyatli yakunlandi!")

        await db.pool.close()
        print("\n✅ Products royhati TABLEsini yaratish muvaffaqiyatli yakunlandi!")

    except Exception as e:
        print(f"\n❌ Xato yuz berdi: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_p())

