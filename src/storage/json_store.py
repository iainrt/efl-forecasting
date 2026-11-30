import json
from pathlib import Path

from src.config import RAW_DATA_DIR


def save_json(
    data: dict,
    filename: str,
) -> Path:

    filepath = RAW_DATA_DIR / filename

    filepath.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with filepath.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False,
        )

    return filepath


def load_json(filename: str) -> dict:

    filepath = RAW_DATA_DIR / filename

    with filepath.open("r", encoding="utf-8") as file:
        return json.load(file)