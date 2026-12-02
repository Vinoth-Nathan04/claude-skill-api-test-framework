"""STATIC TEST DATA loaded from JSON files in this folder (data-driven testing)."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent


def load_json(name: str):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)
