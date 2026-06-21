from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path


def read_file(path: str) -> str:
    p = Path(path)
    if not p.exists():
        return f"[error] 文件不存在: {path}"
    if p.stat().st_size > 100_000:
        return p.read_text(encoding="utf-8", errors="replace")[:100_000] + "\n...[truncated]"
    return p.read_text(encoding="utf-8", errors="replace")


def write_file(path: str, content: str) -> str:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"[ok] 已写入 {p} ({len(content)} 字符)"


def run_code(code: str, language: str = "python", timeout: int = 30) -> str:
    if language != "python":
        return f"[error] 暂不支持语言: {language}"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
        tmp = Path(f.name)
    try:
        r = subprocess.run(
            ["python", str(tmp)],
            capture_output=True, text=True, timeout=timeout,
            cwd=tmp.parent,
        )
        out = r.stdout.strip()
        err = r.stderr.strip()
        parts = []
        if out:
            parts.append(f"[stdout]\n{out[:4000]}")
        if err:
            parts.append(f"[stderr]\n{err[:4000]}")
        return "\n".join(parts) if parts else "[ok] 无输出"
    except subprocess.TimeoutExpired:
        return f"[error] 超时 ({timeout}s)"
    finally:
        tmp.unlink(missing_ok=True)


TOOLS = {
    "read_file": {
        "name": "read_file",
        "description": "读取文件内容",
        "params": {"path": "文件路径"},
        "fn": read_file,
    },
    "write_file": {
        "name": "write_file",
        "description": "写入文件",
        "params": {"path": "文件路径", "content": "文件内容"},
        "fn": write_file,
    },
    "run_code": {
        "name": "run_code",
        "description": "执行 Python 代码",
        "params": {"code": "Python 代码", "language": "python"},
        "fn": run_code,
    },
}


def parse_tool_call(text: str) -> tuple[str, dict] | None:
    m = re.search(r"TOOL:\s*(\w+).*?PARAM:\s*(\{.*?\})", text, re.DOTALL)
    if not m:
        return None
    try:
        return m.group(1), json.loads(m.group(2))
    except json.JSONDecodeError:
        return None


async def execute_tool(name: str, params: dict) -> str:
    tool = TOOLS.get(name)
    if not tool:
        return f"[error] 未知工具: {name}"
    try:
        return tool["fn"](**params)
    except Exception as e:
        return f"[error] {e}"
