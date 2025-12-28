from typing import Union
# from typing import Any, Dict, List, Optional, Tuple
import sys
from datetime import datetime
from pathlib import Path
import asyncpg
from asyncpg import Connection
from asyncpg.pool import Pool
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent.parent  # LEVEL 3 = yangi_tes_bot

# 📌 Project rootni python yo‘liga qo‘shamiz
sys.path.insert(0, str(project_root))

# print("📌 current file:", current_file)
# print("📌 project root:", project_root)
# print("📌 project root exists?", project_root.exists())
# print("📁 project root content:", list(project_root.iterdir()))

from data import config


class Database:

    def __init__(self):
        self.pool: Union[Pool, None] = None

    async def create(self):
        self.pool = await (asyncpg.create_pool
            (
            user=config.DB_USER,
            password=config.DB_PASS,
            host=config.DB_HOST,
            port=config.DB_PORT,
            database=config.DB_NAME
        ))

    async def execute(self, command, *args,
                      fetch: bool = False,
                      fetchval: bool = False,
                      fetchrow: bool = False,
                      execute: bool = False
                      ):
        async with self.pool.acquire() as connection:
            connection: Connection
            async with connection.transaction():
                if fetch:
                    result = await connection.fetch(command, *args)
                elif fetchval:
                    result = await connection.fetchval(command, *args)
                elif fetchrow:
                    result = await connection.fetchrow(command, *args)
                elif execute:
                    result = await connection.execute(command, *args)
            return result

    # =======================================================================================================================
    #     USERS TABLE
    # =======================================================================================================================

    async def create_table_users(self):
        sql = """
        CREATE TABLE IF NOT EXISTS Users (
        id SERIAL PRIMARY KEY UNIQUE,
        full_name VARCHAR(255) NOT NULL,
        username VARCHAR(255) ,
        telegram_id BIGINT NOT NULL UNIQUE, 
        email VARCHAR(255),
        language TEXT DEFAULT 'uz',
        phone VARCHAR(255),
        created_at TIMESTAMP(0) DEFAULT CURRENT_TIMESTAMP
        );
        """
        await self.execute(sql, execute=True)

    @staticmethod
    def format_args(sql, parameters: dict):
        sql += " AND ".join([
            f"{item} = ${num}" for num, item in enumerate(parameters.keys(),
                                                          start=1)
        ])
        return sql, tuple(parameters.values())

    async def add_user(self, full_name: str, username: str, telegram_id: int, email=None, language='uz', phone=None):
        # sql = "INSERT INTO users (full_name, username, telegram_id) VALUES($1, $2, $3) returning *"
        sql = """
        INSERT INTO users(full_name, username, telegram_id,email,language,phone)
        VALUES($1, $2, $3, $4, $5, $6)
        ON CONFLICT (telegram_id) DO NOTHING
        RETURNING *
        """
        return await self.execute(sql, full_name, username, telegram_id, email, language, phone, fetchrow=True)

    async def select_all_users(self):
        sql = "SELECT * FROM Users"
        return await self.execute(sql, fetch=True)

    async def select_user(self, **kwargs):
        sql = "SELECT * FROM Users WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)

    async def get_user(self, **kwargs):
        sql = "SELECT * FROM Users WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)

    async def update_user_phone(self, telegram_id: int, phone: str):
        """
        Foydalanuvchining telefon raqamini yangilaydi yoki qo‘shadi.
        """
        sql = """
            UPDATE Users
            SET phone = $1
            WHERE telegram_id = $2
            RETURNING *
        """
        return await self.execute(sql, phone, telegram_id, fetchrow=True)

    async def count_users(self):
        sql = "SELECT COUNT(*) FROM Users"
        return await self.execute(sql, fetchval=True)

    async def update_user_username(self, username, telegram_id):
        sql = "UPDATE Users SET username=$1 WHERE telegram_id=$2"
        return await self.execute(sql, username, telegram_id, execute=True)

    async def delete_users(self):
        await self.execute("DELETE FROM Users WHERE TRUE", execute=True)

    async def drop_users(self):
        await self.execute("DROP TABLE Users", execute=True)

    # =======================================================================================================================
    #    PRODUCTS TABLE
    # =======================================================================================================================
    async def create_table_products(self):
        """Products jadvalini yaratish"""
        sql = """
           CREATE TABLE IF NOT EXISTS Products (
               product_id SERIAL PRIMARY KEY UNIQUE,
               product_name VARCHAR(255) NOT NULL,
               cost BIGINT NOT NULL,
               measurement VARCHAR(255) NOT NULL,
               type_of_product VARCHAR(255) NOT NULL,
               under_type_of_product VARCHAR(255) NOT NULL,
               product_photo VARCHAR(255),
               created_at TIMESTAMP(0) DEFAULT CURRENT_TIMESTAMP
           );
           """
        await self.execute(sql, execute=True)

    async def add_product(
            self,
            product_name: str,
            cost: int,
            measurement="dona",
            type_of_product=None,
            under_type_of_product=None,
            product_photo=None):
        # sql = "INSERT INTO users (full_name, username, telegram_id) VALUES($1, $2, $3) returning *"
        sql = """
            INSERT INTO Products(
            product_name,
            cost,
            measurement,
            type_of_product,
            under_type_of_product,
            product_photo)
            VALUES($1, $2, $3, $4, $5, $6)
            RETURNING *
            """
        return await self.execute(
            sql,
            product_name,
            cost,
            measurement,
            type_of_product,
            under_type_of_product,
            product_photo,
            fetchrow=True)

    async def select_all_products(self):
        sql = "SELECT * FROM Products"
        return await self.execute(sql, fetch=True)

    async def select_product(self, **kwargs):
        sql = "SELECT * FROM Products WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)
    async def get_product(self, **kwargs):
        sql = "SELECT * FROM Products WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetch=True)


    async def count_products(self):
        sql = "SELECT COUNT(*) FROM Products"

    async def update_product_photo(self, product_id, product_photo):
        sql = "UPDATE Products SET product_photo=$2 WHERE product_id=$1"
        return await self.execute(sql, product_id, product_photo, execute=True)

    # async def set_product_photo(self, product_id, product_photo):
    #     sql = """
    #         UPDATE Products
    #         SET product_photo = $1
    #         WHERE product_id = $2
    #     """
    #     return await self.execute(sql, product_photo, product_id, execute=True)

    async def update_product(self, product_id, product_name):
        sql = "UPDATE Products SET product_name=$2 WHERE product_id=$1"
        return await self.execute(sql, product_id, product_name, execute=True)

    async def update_product_cost(self, product_id, cost):
        sql = "UPDATE Products SET cost=$2 WHERE product_id=$1"
        return await self.execute(sql, product_id, cost, execute=True)

    async def delete_product(self):
        await self.execute("DELETE FROM Products WHERE TRUE", execute=True)

    async def drop_products(self):
        await self.execute("DROP TABLE IF EXISTS Products", execute=True)

    # =======================================================================================================================
    #    ORDERS TABLE
    # =======================================================================================================================
    async def create_table_orders(self):
        """Orders jadvalini yaratish faqat user buyurtma  tugmasini bosganda yaratiladi
        va Products larni tanlab bolib Buyurtma qilish tugmasini bosgungacha ichida malumot saqlaydi qolgan vaqt doim
        tozalab tashlaydi yaniy, faqat birdona user uchun ishlaydi """
        sql = """
           CREATE TABLE IF NOT EXISTS Orders (
           order_id SERIAL PRIMARY KEY,
           user_name VARCHAR(255) NOT NULL,
           telegram_id BIGINT NOT NULL,
           product_name VARCHAR(255) NOT NULL,
           order_cost BIGINT NOT NULL,
           created_at TIMESTAMP(0) DEFAULT CURRENT_TIMESTAMP
           
           
        ); """
        await self.execute(sql, execute=True)
    async def add_orders(
            self,
            user_name:str,
            telegram_id:int,
            product_name:str,
            order_cost:int,
            ):
        # sql = "INSERT INTO users (full_name, username, telegram_id) VALUES($1, $2, $3) returning *"
        sql = """
            INSERT INTO Orders(
            user_name,
            telegram_id,
            product_name,
            order_cost)
            VALUES($1, $2, $3, $4)
            RETURNING *
            """
        return await self.execute(
            sql,
            user_name,
            telegram_id,
            product_name,
            order_cost,
            fetchrow=True)
    async def select_all_order(self,telegram_id: int):
        sql = "SELECT * FROM Orders WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, fetch=True)

    async def select_all_orders(self):
        sql = "SELECT * FROM Orders"
        return await self.execute(sql, fetch=True)
    async def drop_orders(self):
        await self.execute("DROP TABLE IF EXISTS Orders", execute=True)
    async def delete_orders(self):
        await self.execute("DELETE FROM Orders WHERE TRUE", execute=True)

    async def delete_order(self, telegram_id: int):
        sql = "DELETE FROM Orders WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, execute=True)
    # =======================================================================================================================
    #    ORDER_PAKAGE TABLE
    # =======================================================================================================================
    async def create_table_order_pak(self):
        """Order_paK jadvalini yaratish faqat user  Buyurtmani tastiqlash tugmasini bosganda yaratiladi va orders ichidagi
         malumot saqlaydi """

        sql = """
           CREATE TABLE IF NOT EXISTS Order_pak (
           order_pak_id SERIAL PRIMARY KEY,
           user_name VARCHAR(255) NOT NULL,
           telegram_id BIGINT NOT NULL,
           in_pak VARCHAR(4000) NOT NULL,
           total_cost BIGINT NOT NULL,
           phone VARCHAR(255) NOT NULL,
           location VARCHAR(255),
           created_at TIMESTAMP(0) DEFAULT CURRENT_TIMESTAMP
           

        ); """
        await self.execute(sql, execute=True)

    # Asosiy table mijoz buyurtmasi songi korinishi saqlanadi
    async def add_order_pac(
            self,
            user_name:str,
            telegram_id:int,
            in_pak:str,
            total_cost:int,
            phone: int | None = None,
            location: str | None = None
            ):
        # sql = "INSERT INTO users (full_name, username, telegram_id) VALUES($1, $2, $3) returning *"
        sql = """
            INSERT INTO Order_pak(
            user_name,
            telegram_id,
            in_pak,
            total_cost,
            phone,
            location)
            VALUES($1, $2, $3, $4, $5, $6)
            RETURNING *
            """
        return await self.execute(
            sql,
            user_name,
            telegram_id,
            in_pak,
            total_cost,
            phone,
            location,

            fetchrow=True)



    async def select_all_order_pac_id(self,telegram_id: int):
        sql = "SELECT * FROM Order_pak WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, fetch=True)

    async def select_all_order_pac(self):
        sql = "SELECT * FROM Order_pak"
        return await self.execute(sql, fetch=True)


    async def delete_order_pac(self, telegram_id: int):
        sql = "DELETE FROM Order_pak WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, execute=True)

    async def drop_order_pak(self):
        await self.execute("DROP TABLE IF EXISTS Order_pak", execute=True)

    # =======================================================================================================================
    #    Review TABLE
    # =======================================================================================================================


    async def create_table_review(self):
        """Review jadvalini yaratish faqat user  menyudagi bitor mahsulot ustiga bosganda va fikr qoldirishni bossa yaratiladi ichidagi
         malumot saqlaydi """

        sql = """
           CREATE TABLE IF NOT EXISTS Review (
           review_id SERIAL PRIMARY KEY,
           user_name VARCHAR(255) NOT NULL,
           telegram_id BIGINT NOT NULL,
           product_id BIGINT NOT NULL,
           product_name VARCHAR(255) NOT NULL,
           review_type BIGINT,
           review_text VARCHAR(4000),
           review_mark INT NULL,
           created_at TIMESTAMP(0) DEFAULT CURRENT_TIMESTAMP

        ); """
        await self.execute(sql, execute=True)

    # Asosiy table mijoz buyurtmasi songi korinishi saqlanadi
    async def add_review(
            self,
            user_name: str,
            telegram_id: int,
            product_id:int,
            product_name:str,
            review_type:int | None = None,
            review_text: str | None = None,
            review_mark = 5

    ):
        # sql = "INSERT INTO users (full_name, username, telegram_id) VALUES($1, $2, $3) returning *"
        sql = """
            INSERT INTO Review(
            user_name,
            telegram_id,
            product_id,
            product_name,
            review_type,
            review_text,
            review_mark)
            VALUES($1, $2, $3, $4, $5, $6,$7)
            RETURNING *;
            """
        return await self.execute(
            sql,
            user_name,
            telegram_id,
            product_id,
            product_name,
            review_type,
            review_text,
            review_mark,
            fetchrow=True)

    async def select_all_review_by_p_id(self, product_id: int):
        sql = "SELECT * FROM Review WHERE product_id=$1"
        return await self.execute(sql, product_id, fetch=True)

    async def select_all_reviews(self):
        sql = "SELECT * FROM Review ORDER BY review_id DESC"
        return await self.execute(sql, fetch=True)

    async def get_review_by_id(self, review_id):
        sql = "SELECT * FROM Review WHERE review_id=$1"
        return await self.execute(sql, review_id,fetchrow=True)

    async def delete_review(self, review_id):
        sql = "DELETE FROM Review WHERE review_id=$1"
        return await self.execute(sql, review_id, execute=True)

    async def select_last_7_days_reviews(self):
        sql = """
            SELECT * FROM Review 
            WHERE created_at >= NOW() - INTERVAL '7 days'
            ORDER BY created_at DESC
        """
        return await self.execute(sql,fetch=True)

    async def update_review_mark(self, review_id: int, review_mark: int):
        sql = """
            UPDATE review
            SET review_mark = $1
            WHERE review_id = $2
            RETURNING *;
        """
        return await self.execute(sql, review_mark, review_id, fetchrow=True)


    # ==================================================================================================================
    #    Review_media TABLE
    # ==================================================================================================================
    async def create_table_review_media(self):
        """Reviewga media qoshish va kelgusida undan foydalanish uchun kk harqanday  turidagi media
                 malumot saqlaydi """
        sql = """
            CREATE TABLE IF NOT EXISTS Review_media (
            media_id SERIAL PRIMARY KEY,
            telegram_id BIGINT NOT NULL,
            review_id BIGINT NOT NULL,
            file_id TEXT NOT NULL,
            media_type TEXT CHECK (media_type IN ('photo', 'video','gif','document')),
            created_at TIMESTAMP(0) DEFAULT NOW()
        ); """
        await self.execute(sql, execute=True)
    async def add_media(
            self,
            telegram_id=int,
            review_id=int,
            file_id=str,
            media_type=str,
    ):
        sql = """
        INSERT INTO Review_media(
        telegram_id,
        review_id,
        file_id,
        media_type
        )
        VALUES($1, $2, $3, $4)
        RETURNING *;
        """

        return await self.execute(
            sql,
            telegram_id,
            review_id,
            file_id,
            media_type,
            fetchrow=True
        )
    async def get_media(self, review_id, telegram_id=int):
        sql = """ SELECT * FROM Review_media WHERE review_id=$1 AND telegram_id=$2 """
        return await self.execute(sql, review_id, telegram_id,fetch=True)
    async def delete_media(self, media_id, telegram_id=int):
        sql = """ DELETE FROM Review_media WHERE media_id=$1 """
        return await self.execute(sql, media_id, telegram_id,fetch=True)
    async def get_media_by_type_media(self, media_id,media_type=str):
        sql = """ SELECT * FROM Review_media WHERE media_id=$1, media_type=$2 """
        return await self.execute(sql, media_id, media_type,fetch=True)



    # ==================================================================================================================
    #    Invoice TABLE
    # ==================================================================================================================
    async def create_table_invoice(self):
        """invoice qoshish foydalanuvchidan to'lov qabulqilinganda malumot saqlash uchun kk  """
        sql = """
            CREATE TABLE IF NOT EXISTS Invoice (
            invoice_id SERIAL PRIMARY KEY UNIQUE,
            order_id BIGINT NOT NULL UNIQUE ,
            user_id BIGINT NOT NULL,
            phone VARCHAR(255) NOT NULL,
            user_name VARCHAR(255) NOT NULL,
            total_cost BIGINT NOT NULL,
            courier_tip BIGINT,
            order_status TEXT CHECK ( order_status IN('ready','not_ready')),
            payment_method TEXT CHECK (payment_method IN ('click_p', 'click_all', 'by_courier', 'self_payment')),
            payment_status TEXT CHECK (payment_status IN ('paid_p', 'paid_all','seff_paid', 'not_paid','not_ready_for_payment','waiting_payment')),
            delivery_status TEXT CHECK (delivery_status IN ('not_ready_for_deliver','not_delivered','on_the_way','delivered')),
            delivered_at TIMESTAMP(0),
            created_at TIMESTAMP(0) DEFAULT NOW()
        );"""
        await self.execute(sql, execute=True)

    async def add_invoice(
            self,
            order_id: int,
            user_id:int,
            phone:str,
            user_name:str,
            total_cost: int,
            courier_tip: int,
            order_status:str,
            payment_method: str,
            payment_status: str,
            delivery_status: str,
    ):
        sql = """
        INSERT INTO invoice (
            order_id,
            user_id,
            phone,
            user_name,
            total_cost,
            courier_tip,
            order_status,
            payment_method,
            payment_status,
            delivery_status
        )
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
        RETURNING *;
        """
        return await self.execute(
            sql,
            order_id,
            user_id,
            phone,
            user_name,
            total_cost,
            courier_tip,
            order_status,
            payment_method,
            payment_status,
            delivery_status,
            fetchrow=True
        )
    async def get_invoice(self, order_id:int):
        sql = """ SELECT * FROM Invoice WHERE order_id=$1 """
        return await self.execute(sql, order_id,fetch=True)
    async def delete_invoice(self, order_id:int):
        sql = """ DELETE FROM Invoice WHERE order_id=$1 """
        return await self.execute(sql, order_id,execute=True)
    async def get_invoice_status(self, payment_status:str):
        sql = """ SELECT * FROM Invoice WHERE payment_status=$1 """
        return await self.execute(sql, payment_status,fetch=True)

    async def update_delivered_at(
            self,
            order_id: int,
            delivered_at: datetime
    ):
        sql = """
        UPDATE invoice SET delivered_at=$1 WHERE order_id=$2
        """
        return await self.execute(sql, delivered_at, order_id, execute=True)

    async def get_not_delivered(self):
        sql = """
        SELECT *
        FROM Invoice
        WHERE delivery_status = 'on_the_way'
        AND order_status='ready'
        AND( payment_status = 'paid_p' OR payment_status = 'paid_all' OR payment_status = 'waiting_payment' )
       
        """
        return await self.execute(sql, fetch=True)

    async def get_not_readies(self):
        sql = """
         SELECT *
         FROM Invoice
         WHERE order_status = 'not_ready'
         """
        return await self.execute(sql, fetch=True)

    async def update_ready_status(self,order_id:int,order_status:str):
        sql = """UPDATE invoice SET order_status=$1 WHERE order_id=$2 """
        return await self.execute(sql,order_status,order_id, execute=True)


    async def get_unpaid_invoices(self):
        sql = """
        SELECT *
        FROM Invoice
        WHERE payment_status = 'waiting_payment'
        AND order_status = 'ready'
        """
        return await self.execute(sql, fetch=True)
    async def update_delivery_status(self,order_id:int,delivery_status:str):
        sql = """ UPDATE Invoice SET delivery_status=$1 WHERE order_id=$2"""
        return await self.execute(sql, delivery_status, order_id, execute=True)
    async def update_order_status(self,order_id:int,order_status:str):
        sql = """ UPDATE Invoice SET order_status=$1 WHERE order_id=$2"""
        return await self.execute(sql, order_status, order_id, execute=True)
    async def update_payment_status(self, payment_status:str,order_id:str):
        sql = """UPDATE Invoice SET payment_status=$1 WHERE order_id=$2"""
        return await self.execute(sql, payment_status, order_id, execute=True)






