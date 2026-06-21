from __future__ import annotations

import pytest
from core.cache import SemanticCache


@pytest.mark.asyncio
async def test_cache_set_get():
    cache = SemanticCache(threshold=0.92)
    await cache.set("key1", {"result": "hello"})
    payload, similarity = await cache.get("key1")
    assert payload == {"result": "hello"}
    assert similarity == 1.0


@pytest.mark.asyncio
async def test_cache_miss():
    cache = SemanticCache(threshold=0.92)
    payload, similarity = await cache.get("nonexistent")
    assert payload is None
    assert similarity == 0.0


@pytest.mark.asyncio
async def test_cache_overwrite():
    cache = SemanticCache(threshold=0.92)
    await cache.set("key1", {"v": 1})
    await cache.set("key1", {"v": 2})
    payload, _ = await cache.get("key1")
    assert payload == {"v": 2}
