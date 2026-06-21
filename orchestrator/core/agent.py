from __future__ import annotations

from typing import AsyncIterator

from openai import AsyncOpenAI

from core.tools import parse_tool_call, execute_tool


class Agent:
    """接收指令，执行工具，返回结果。无持久记忆，单次对话后状态清零。"""

    def __init__(self, client: AsyncOpenAI, model: str) -> None:
        self.client = client
        self.model = model

    async def execute(self, instruction: str) -> str:
        messages = [
            {"role": "system", "content": (
                "You are a capable agent. Complete the given instruction using available tools.\n"
                "You have tools: write_file(path, content), read_file(path), run_code(code).\n"
                "To call a tool, write:\nTOOL: <name>\nPARAM: <json>\n"
                "Wait for TOOL RESULT before the next step. When done, give a final answer."
            )},
            {"role": "user", "content": instruction},
        ]
        collected: list[str] = []

        for _ in range(5):
            stream = await self._stream(messages)
            raw = ""
            async for chunk in stream:
                raw += chunk
            collected.append(raw)

            tc = parse_tool_call(raw)
            if not tc:
                break

            messages.append({"role": "assistant", "content": raw})
            result = await execute_tool(*tc)
            messages.append({"role": "user", "content": f"TOOL RESULT:\n{result}"})

        return "\n".join(collected)

    async def _stream(self, messages: list[dict]) -> AsyncIterator[str]:
        stream = await self.client.chat.completions.create(
            model=self.model, messages=messages, stream=True,
        )
        async def gen():
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        return gen()
