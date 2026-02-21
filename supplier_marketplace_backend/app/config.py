import os
from dotenv import load_dotenv

load_dotenv()


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://sm_user:sm_password@localhost:5433/supplier_marketplace",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    _raw_upload = os.getenv("UPLOAD_FOLDER", os.path.join("uploads", "licenses"))
    UPLOAD_FOLDER = _raw_upload if os.path.isabs(_raw_upload) else os.path.join(BASE_DIR, _raw_upload)
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", "16777216"))  # 16MB

    # JWT & Admin
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@example.com")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")