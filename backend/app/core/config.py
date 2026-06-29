from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import os


@dataclass(frozen=True)
class Settings:
    app_name: str = "Model of Care Worklist"
    data_dir: Path = Path(os.getenv("DATA_DIR", Path(__file__).resolve().parents[2] / "data"))
    # Fixed date keeps assessment output deterministic. In production this becomes date.today().
    as_of_date: date = date.fromisoformat(os.getenv("AS_OF_DATE", "2026-04-15"))
    cors_origins: tuple[str, ...] = ("http://localhost:5173", "http://127.0.0.1:5173")
    cors_origin_regex: str = (
        r"^https?://("
        r"localhost|127\.0\.0\.1|"
        r"10(?:\.\d{1,3}){3}|"
        r"192\.168(?:\.\d{1,3}){2}|"
        r"172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2}"
        r")(?::\d+)?$"
    )


settings = Settings()
