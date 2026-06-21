from __future__ import annotations

import tiktoken

enc = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    return len(enc.encode(text))


def usage_pct(used: int, limit: int) -> float:
    return used / limit if limit else 0


def summarize_for_context(messages: list[dict], max_tokens: int = 8000) -> list[dict]:
    total = sum(count_tokens(m.get("content", "")) for m in messages)
    if total <= max_tokens:
        return messages

    kept: list[dict] = []
    current = 0
    for m in reversed(messages):
        t = count_tokens(m.get("content", ""))
        if current + t <= max_tokens:
            kept.insert(0, m)
            current += t
        else:
            break

    if len(kept) < len(messages):
        summary = (
            f"[上下文压缩: 省略了 {len(messages) - len(kept)} 条历史消息, "
            f"原始 {total} tokens → 保留 {current} tokens]"
        )
        kept.insert(0, {"role": "system", "content": summary})

    return kept
