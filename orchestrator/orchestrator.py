from __future__ import annotations

import asyncio
import json
import time
from typing import Any

from openai import AsyncOpenAI

from core.config import OrchestratorConfig
from core.agent import Agent
from core.tracer import init_db, save_trace
from core.models import Trace, TaskStatus
from core.session import load_history, save_turn
from core.streaming import print_header, print_summary


class Orchestrator:
    def __init__(self, config: OrchestratorConfig) -> None:
        self.config = config
        self._clients: dict[str, AsyncOpenAI] = {}

    def _get_client(self, provider_name: str = "") -> AsyncOpenAI:
        name = provider_name or self.config.model.provider
        if name not in self._clients:
            p = self.config.get_provider(name)
            key = p.resolve_api_key()
            url = p.resolve_base_url()
            if not key:
                raise RuntimeError(
                    f"No API key for provider '{name}'. "
                    f"Set --api-key or ${name.upper()}_API_KEY."
                )
            kwargs: dict[str, Any] = {"api_key": key}
            if url:
                kwargs["base_url"] = url
            self._clients[name] = AsyncOpenAI(**kwargs)
        return self._clients[name]

    async def run(self, prompt: str, session: str = "") -> dict[str, Any]:
        await init_db()
        start_time = time.monotonic()
        run_id = ""

        client = self._get_client()
        model = self.config.model.name
        history = load_history(session) if session else []

        print_header(f"session: {session or '无'}  model: {model}")

        if session:
            save_turn(session, "user", prompt)

        # ---- 简化的 Master 循环 ----
        # Step 1: 判断要不要调子 Agent
        answer = await self._master_decide(client, model, prompt, history)

        if answer is None:
            # Step 2: 需要子 Agent → 生成指令 → 并行执行
            instructions = await self._master_plan(client, model, prompt, history)
            sub_results = await asyncio.gather(*[
                self._run_sub_agent(instr) for instr in instructions
            ])
            # Step 3: 综合
            answer = await self._master_synthesize(
                client, model, prompt, history, sub_results,
            )

        if session:
            save_turn(session, "assistant", answer)

        elapsed = time.monotonic() - start_time
        print_summary("", elapsed, 0, 1, 0)

        return {
            "success": True, "outputs": [answer],
            "elapsed": elapsed, "total_tokens": 0,
        }

    async def _master_decide(
        self, client: AsyncOpenAI, model: str, prompt: str, history: list[dict],
    ) -> str | None:
        """判断是否可以直接回答。返回 None 表示需要子 Agent。"""
        msgs = [
            {"role": "system", "content": (
                "Decide if the user's request needs sub-agents (research, code execution, file operations).\n"
                "If simple question or conversation → respond directly.\n"
                "If needs tools/search/execution → reply ONLY with: CALL_AGENTS\n"
            )},
        ]
        for h in history[-6:]:
            msgs.append({"role": h["role"], "content": str(h["content"])[:500]})
        msgs.append({"role": "user", "content": prompt})

        resp = await client.chat.completions.create(model=model, messages=msgs)
        text = resp.choices[0].message.content or ""
        if "CALL_AGENTS" in text:
            return None
        return text

    async def _master_plan(
        self, client: AsyncOpenAI, model: str, prompt: str, history: list[dict],
    ) -> list[str]:
        """生成子 Agent 指令列表。"""
        msgs = [
            {"role": "system", "content": (
                "Generate 1-3 instructions for sub-agents. Return JSON array of strings ONLY.\n"
                'Example: ["research: Python asyncio performance benchmarks", '
                '"code: write and run a benchmark script"]\n'
                "Each instruction is a complete, self-contained task. No context from user needed."
            )},
        ]
        for h in history[-4:]:
            msgs.append({"role": h["role"], "content": str(h["content"])[:300]})
        msgs.append({"role": "user", "content": prompt})

        resp = await client.chat.completions.create(model=model, messages=msgs)
        text = resp.choices[0].message.content or ""
        try:
            instructions = json.loads(text)
            if isinstance(instructions, list):
                return instructions
        except json.JSONDecodeError:
            pass
        return [prompt]

    async def _run_sub_agent(self, instruction: str) -> str:
        client = self._get_client()
        agent = Agent(client, self.config.model.name)
        print_header(f"[sub] {instruction[:80]}...")
        result = await agent.execute(instruction)
        return result

    async def _master_synthesize(
        self, client: AsyncOpenAI, model: str, prompt: str,
        history: list[dict], sub_results: list[str],
    ) -> str:
        """综合子 Agent 结果，生成最终回答。"""
        msgs = [
            {"role": "system", "content": (
                "You are the master agent. Synthesize sub-agent results into a final response.\n"
                "Include citations, data, and clear reasoning. Address the user's original request."
            )},
        ]
        for h in history[-4:]:
            msgs.append({"role": h["role"], "content": str(h["content"])[:300]})
        msgs.append({"role": "user", "content": prompt})
        for i, r in enumerate(sub_results):
            msgs.append({"role": "system", "content": f"Sub-agent {i+1} result:\n{r}"})

        resp = await client.chat.completions.create(model=model, messages=msgs)
        return resp.choices[0].message.content or ""
