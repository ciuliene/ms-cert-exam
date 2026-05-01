"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    """Application settings."""

    moonshot_api_key: str | None = os.getenv("MOONSHOT_API_KEY")
    moonshot_base_url: str = os.getenv("MOONSHOT_BASE_URL", "https://api.moonshot.ai/v1")
    moonshot_model: str = os.getenv("MOONSHOT_MODEL", "moonshot-v1-8k")
    request_timeout: int = int(os.getenv("REQUEST_TIMEOUT", "60"))
    questions_per_exam: int = int(os.getenv("QUESTIONS_PER_EXAM", "10"))

    @property
    def ai_enabled(self) -> bool:
        return bool(self.moonshot_api_key)


CONFIG = Config()
