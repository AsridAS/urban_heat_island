import os
from dotenv import load_dotenv

load_dotenv()  # reads the .env file

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_NAME = os.getenv("DB_NAME", "uhi_db")

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    REPORT_FOLDER = os.path.join(BASE_DIR, "generated_reports")
    MODEL_FOLDER = os.path.join(BASE_DIR, "models", "saved_model")

    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB upload limit
    ALLOWED_EXTENSIONS = {"csv"}

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    @staticmethod
    def check():
        missing = [k for k in ("SECRET_KEY", "DB_USER", "DB_PASSWORD")
                   if not os.getenv(k)]
        if missing:
            raise RuntimeError(f"Missing values in .env: {', '.join(missing)}")