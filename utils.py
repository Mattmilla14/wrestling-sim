import json
import os
import random
from typing import List


def clamp(v, a, b):
    return max(a, min(b, v))


def generate_name(rng: random.Random = None) -> str:
    if rng is None:
        rng = random
    adjectives = ["Iron", "Crimson", "Steel", "Wild", "Shadow", "Thunder", "Lightning", "Mighty"]
    nouns = ["Wolf", "Titan", "Raptor", "Falcon", "Phantom", "Giant", "Brawler", "Crusher"]
    return f"{rng.choice(adjectives)} {rng.choice(nouns)}"


def load_records(path: str = "records.json") -> dict:
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_records(wrestlers: List[object], path: str = "records.json") -> None:
    records = load_records(path)
    for w in wrestlers:
        records[w.name] = {"wins": getattr(w, "wins", 0), "losses": getattr(w, "losses", 0)}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
