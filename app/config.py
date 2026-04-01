import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    RSS_URL = os.getenv("RSS_URL")
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/rss.db"
        )
    
settings = Settings()
