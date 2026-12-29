from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    def __init__(self) -> None:
        self.app_name: str = "INGRES AI Virtual Assistant"
        self.app_version: str = "1.0.0"
        self.base_dir: Path = BASE_DIR
        self._runtime_gemini_key: str = ""
        raw_db = os.getenv("DB_PATH", "ingres.db")
        db_path = Path(raw_db)
        if not db_path.is_absolute():
            db_path = BASE_DIR / db_path
        self.db_path: Path = db_path
        self.gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
        raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
        self.cors_origins: list[str] = [o.strip() for o in raw_origins.split(",") if o.strip()]

    @property
    def gemini_api_key(self) -> str:
        if self._runtime_gemini_key:
            return self._runtime_gemini_key
        return (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()

    @property
    def gemini_configured(self) -> bool:
        return bool(self.gemini_api_key)

    def set_runtime_gemini_key(self, key: str) -> None:
        self._runtime_gemini_key = key.strip()


settings = Settings()
