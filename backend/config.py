from datetime import timedelta
from pathlib import Path


# Absolute path of the backend folder
BASE_DIR = Path(__file__).resolve().parent

# SQLite database file path
DATABASE_PATH = (BASE_DIR / "trekking.db").as_posix()


class Config:
    # Used internally by Flask
    SECRET_KEY = "tma-v2-secret-key"

    # SQLite database configuration
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT authentication configuration
    JWT_SECRET_KEY = "tma-v2-jwt-secret-key"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)