from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    database_url: str = f"sqlite+aiosqlite:///{BASE_DIR}/data/db/fashion_loop.db"
    db_path: str = str(BASE_DIR / "data" / "db" / "fashion_loop.db")
    snapshots_dir: str = str(BASE_DIR / "data" / "snapshots")
    anthropic_api_key: str = ""
    admin_token: str = "dev-token-change-in-prod"
    frontend_url: str = "http://localhost:3000"
    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = {"env_file": str(BASE_DIR / ".env"), "env_file_encoding": "utf-8"}


settings = Settings()
