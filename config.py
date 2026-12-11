import os
from dotenv import load_dotenv

load_dotenv()  # читает .env и кладёт значения в os.environ


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///app.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MAIL_SERVER = os.environ.get("MAIL_SERVER", "localhost")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 25))
    MAIL_SUPPRESS_SEND = bool(int(os.environ.get("MAIL_SUPPRESS_SEND", 1)))
    MAIL_DEFAULT_SENDER = "noreply@finance-tracker.local"   