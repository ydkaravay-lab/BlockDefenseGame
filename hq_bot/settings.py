from dataclasses import dataclass
from pathlib import Path
import os
@dataclass(frozen=True)
class Settings:
    token: str
    data_dir: Path
def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Не задан BOT_TOKEN (env).")
    return Settings(
        token=token,
        data_dir=Path("data"),
    )