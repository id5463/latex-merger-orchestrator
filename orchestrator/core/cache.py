from __future__ import annotations

from typing import Any


class SemanticCache:
    def __init__(self, threshold: float = 0.92) -> None:
        self.threshold = threshold
        self._store: dict[str, tuple[list[float], dict]] = {}

    async def get(self, key: str) -> tuple[dict | None, float]:
        if key in self._store:
            _, payload = self._store[key]
            return payload, 1.0
        return None, 0.0

    async def set(self, key: str, payload: dict[str, Any], embedding: list[float] | None = None) -> None:
        self._store[key] = (embedding or [], payload)

    async def search(self, embedding: list[float], limit: int = 1) -> list[dict]:
        return []
