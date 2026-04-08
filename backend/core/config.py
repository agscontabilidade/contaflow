from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "ContaFlow"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    SECRET_KEY: str

    # Supabase
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_KEY: str

    # Database (Supabase PostgreSQL direct)
    DATABASE_URL: str

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"

    # Claude API (geração de código)
    ANTHROPIC_API_KEY: str

    # CapSolver (resolução de CAPTCHA)
    CAPSOLVER_API_KEY: Optional[str] = None

    # Google Drive
    GOOGLE_DRIVE_CREDENTIALS: Optional[str] = None

    # Execução de robôs
    ROBOT_SCREENSHOT_DIR: str = "./screenshots"
    ROBOT_LOGS_DIR: str = "./logs"
    MAX_ROBOTS_CONCURRENT: int = 5
    ROBOT_TIMEOUT_SECONDS: int = 300

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
