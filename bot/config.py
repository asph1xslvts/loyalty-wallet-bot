from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(slots=True)
class Config:
    """Application configuration loaded from environment variables."""

    bot_token: str
    db_path: str = "cards.sqlite3"


def _read_bot_token_file() -> str:
    """Read bot token from bot_token.txt in project root."""
    token_path = Path(__file__).resolve().parent.parent / "bot_token.txt"
    if not token_path.exists():
        return ""
    return token_path.read_text(encoding="utf-8").strip()


def load_config() -> Config:
    """Load and validate configuration from project files and env."""
    bot_token = _read_bot_token_file()
    db_path = os.getenv("DB_PATH", "cards.sqlite3").strip() or "cards.sqlite3"

    if not bot_token:
        raise RuntimeError("Файл bot_token.txt не найден или пуст. Вставьте токен одной строкой.")

    return Config(bot_token=bot_token, db_path=db_path)
