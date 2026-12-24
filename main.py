"""Run the app without Docker: python main.py"""
import os
from pathlib import Path

import uvicorn


def load_env(path: Path) -> None:
    """Docker reads the .env file by itself. This does the same without Docker. Variables you already set win."""
    for line in path.read_text(encoding="utf-8-sig").splitlines() if path.exists() else []:
        name, given, value = line.partition("=")
        if given and not name.lstrip().startswith("#"):
            os.environ.setdefault(name.strip(), value.strip().strip("'\""))


if __name__ == "__main__":
    load_env(Path(__file__).parent / ".env")
    uvicorn.run("app.main:app", host="127.0.0.1", port=int(os.getenv("PORT") or 8088))
