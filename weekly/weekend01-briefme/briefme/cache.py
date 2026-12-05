"""A tiny response cache. Day 2 concept: the cheapest token is the one you never send.

Same idea as an HTTP cache or Redis in front of a slow API: key = hash of everything
that affects the answer (model + prompt + input + settings), value = the answer.
Same request twice -> second one is free and instant.
"""

import hashlib
import json
from pathlib import Path


def make_key(**parts) -> str:
    # sort_keys makes the JSON stable, so the same inputs always give the same hash.
    raw = json.dumps(parts, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class MemoryCache:
    """dict-backed cache, handy for tests."""

    def __init__(self):
        self._data: dict[str, str] = {}

    def get(self, key: str) -> str | None:
        return self._data.get(key)

    def set(self, key: str, value: str) -> None:
        self._data[key] = value


class DiskCache:
    """One small file per entry in a folder. Survives restarts. Swap for Redis in production."""

    def __init__(self, folder: str | Path = ".briefme_cache"):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    def get(self, key: str) -> str | None:
        path = self.folder / f"{key}.txt"
        return path.read_text(encoding="utf-8") if path.exists() else None

    def set(self, key: str, value: str) -> None:
        (self.folder / f"{key}.txt").write_text(value, encoding="utf-8")
