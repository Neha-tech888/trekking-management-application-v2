import os
from datetime import timedelta
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = (BASE_DIR / "trekking.db").as_posix()
EXPORT_DIR = BASE_DIR / "generated_exports"
REPORT_DIR = BASE_DIR / "generated_reports"


def env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    # Flask / JWT
    SECRET_KEY = os.getenv("SECRET_KEY", "tma-v2-secret-key-change-me-2026-long-value")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "tma-v2-jwt-secret-key-change-me-2026-long-value")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)

    # SQLite
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Redis is intentionally split into different logical databases:
    # DB 0 -> Celery broker, DB 1 -> application cache, DB 2 -> Celery results.
    REDIS_BROKER_URL = os.getenv("REDIS_BROKER_URL", "redis://127.0.0.1:6379/0")
    CACHE_REDIS_URL = os.getenv("CACHE_REDIS_URL", "redis://127.0.0.1:6379/1")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://127.0.0.1:6379/2")
    CACHE_DEFAULT_TIMEOUT = int(os.getenv("CACHE_DEFAULT_TIMEOUT", "60"))

    # Celery settings. Windows workers should be launched with --pool=solo.
    CELERY = {
        "broker_url": REDIS_BROKER_URL,
        "result_backend": CELERY_RESULT_BACKEND,
        "task_ignore_result": False,
        "task_track_started": True,
        "timezone": os.getenv("CELERY_TIMEZONE", "Asia/Dhaka"),
        "enable_utc": True,
        "broker_connection_retry_on_startup": True,
        "task_always_eager": env_bool("CELERY_TASK_ALWAYS_EAGER", False),
        "task_eager_propagates": True,
    }

    # Email settings used by scheduled reminders and monthly reports.
    # The project still works without email credentials; jobs create in-app
    # notifications and report files. Set MAIL_SUPPRESS_SEND=0 to really send.
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))
    MAIL_USE_TLS = env_bool("MAIL_USE_TLS", True)
    MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "")
    MAIL_SUPPRESS_SEND = env_bool("MAIL_SUPPRESS_SEND", True)

    EXPORT_DIR = str(EXPORT_DIR)
    REPORT_DIR = str(REPORT_DIR)
