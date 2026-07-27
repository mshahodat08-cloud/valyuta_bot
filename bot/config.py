import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env file
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
ADMINS_RAW = os.getenv("ADMINS", "")
ADMINS = [int(admin_id.strip()) for admin_id in ADMINS_RAW.split(",") if admin_id.strip().isdigit()]

DB_PATH = BASE_DIR / os.getenv("DB_PATH", "bot_database.db")

# API Endpoints
CBU_API_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/"
CRYPTO_API_URL = "https://api.coingecko.com/api/v3/simple/price"
