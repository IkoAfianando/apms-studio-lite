import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    app_name: str = os.getenv("APP_NAME", "apms-studio-lite")
    app_env: str = os.getenv("APP_ENV", "dev")
    log_level: str = os.getenv("LOG_LEVEL", "info")
    database_url: str = os.getenv(
        "DATABASE_URL", "postgresql://apms:apms@localhost:5432/apms"
    )


settings = Settings()

