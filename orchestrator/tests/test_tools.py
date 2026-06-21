from __future__ import annotations

import pytest
from pathlib import Path
from core.tools import read_file, write_file, run_code, parse_tool_call


def test_read_file(tmp_path):
    f = tmp_path / "test.txt"
    f.write_text("hello world")
    result = read_file(str(f))
    assert "hello world" in result


def test_read_file_missing():
    result = read_file("/nonexistent/file.txt")
    assert "不存在" in result


def test_write_file(tmp_path):
    f = tmp_path / "out.txt"
    result = write_file(str(f), "content")
    assert "已写入" in result
    assert f.read_text() == "content"


def test_run_code_simple():
    result = run_code("print(42)")
    assert "42" in result


def test_run_code_error():
    result = run_code("raise ValueError('oops')")
    assert "oops" in result or "ValueError" in result


def test_parse_tool_call_valid():
    text = """
I'll write the code now.

TOOL: write_file
PARAM: {"path": "test.py", "content": "print(1)"}
"""
    name, params = parse_tool_call(text)
    assert name == "write_file"
    assert params["path"] == "test.py"


def test_parse_tool_call_none():
    assert parse_tool_call("no tool here") is None
