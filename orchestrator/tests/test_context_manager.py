from __future__ import annotations

import pytest
from core.context_manager import count_tokens, usage_pct, summarize_for_context


def test_count_tokens_english():
    n = count_tokens("Hello world")
    assert n > 0


def test_count_tokens_chinese():
    n = count_tokens("你好世界")
    assert n > 0


def test_count_tokens_empty():
    assert count_tokens("") == 0


def test_usage_pct():
    assert usage_pct(5000, 10000) == 0.5


def test_usage_pct_zero_limit():
    assert usage_pct(100, 0) == 0


def test_summarize_within_limit():
    msgs = [{"role": "user", "content": "Hello" * 100}]
    result = summarize_for_context(msgs, max_tokens=100000)
    assert len(result) == len(msgs)


def test_summarize_exceeds_limit():
    long_text = "hello world " * 3000
    msgs = [
        {"role": "user", "content": long_text},
        {"role": "user", "content": long_text},
    ]
    result = summarize_for_context(msgs, max_tokens=500)
    has_system = any(m.get("role") == "system" for m in result)
    assert has_system or len(result) < len(msgs)


def test_summarize_inserts_compression_note():
    long_text = "hello world " * 5000
    msgs = [{"role": "user", "content": long_text}]
    result = summarize_for_context(msgs, max_tokens=100)
    assert any("上下文压缩" in str(m.get("content", "")) for m in result)
