from __future__ import annotations

import pytest
from unittest.mock import MagicMock, AsyncMock

from core.agent import Agent


class _AsyncIter:
    def __init__(self, text: str):
        self._chunks = [text[i:i+10] for i in range(0, len(text), 10)]

    def __aiter__(self):
        self._idx = 0
        return self

    async def __anext__(self):
        if self._idx >= len(self._chunks):
            raise StopAsyncIteration
        chunk = type("Chunk", (), {
            "choices": [type("Choice", (), {"delta": type("Delta", (), {"content": self._chunks[self._idx]})})]
        })()
        self._idx += 1
        return chunk


def _make_client(text: str = "Task completed."):
    c = MagicMock()
    c.chat = MagicMock()
    c.chat.completions = MagicMock()
    c.chat.completions.create = AsyncMock(return_value=_AsyncIter(text))
    return c


@pytest.mark.asyncio
async def test_agent_simple():
    agent = Agent(_make_client(), "gpt-4o-mini")
    result = await agent.execute("say hello")
    assert "Task completed" in result


@pytest.mark.asyncio
async def test_agent_with_tool():
    agent = Agent(_make_client(
        "TOOL: write_file\nPARAM: {\"path\":\"test.txt\",\"content\":\"hello\"}\nOK."
    ), "gpt-4o-mini")
    result = await agent.execute("write a file")
    assert "OK" in result


@pytest.mark.asyncio
async def test_agent_no_tool_call():
    agent = Agent(_make_client("Just a simple answer."), "gpt-4o-mini")
    result = await agent.execute("what is Python")
    assert "simple answer" in result
