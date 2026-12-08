"""Loads credentials from .env (dev) — never read .env.prod here."""
from pathlib import Path

API_BASE_URL = "http://127.0.0.1:18423"


def _read_env_file(name: str) -> dict:
    path = Path(__file__).parent / name
    out = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        out[key.strip()] = value.strip()
    return out


def get_dev_token() -> str:
    return _read_env_file(".env").get("DEV_TOKEN", "")
