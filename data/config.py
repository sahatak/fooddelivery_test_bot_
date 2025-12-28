from environs import Env

# environs kutubxonasidan foydalanish
import os
env = Env()

# .env fayl data papkasidan bitta yuqorida joylashgan bo‘lgani uchun:
env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
env.read_env(env_path)

# .env fayl ichidan quyidagilarni o'qiymiz
BOT_TOKEN = env.str("BOT_TOKEN")  # Bot toekn
ADMINS = env.list("ADMINS",subcast=int)  # adminlar ro'yxati
IP = env.str("ip")  # Xosting ip manzili
PAY_PROVIDER_TOKEN = env.str("PAY_PROVIDER_TOKEN")#FreedomPayUz_test provayder tokeni

DB_USER = env.str("DB_USER")
DB_PASS = env.str("DB_PASS")
DB_NAME = env.str("DB_NAME")
DB_HOST = env.str("DB_HOST")
DB_PORT = env.str("DB_PORT")