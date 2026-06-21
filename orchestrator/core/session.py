from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from core.config import CONFIG_DIR


def _sessions_dir() -> Path:
    d = CONFIG_DIR / "sessions"
    d.mkdir(parents=True, exist_ok=True)
    return d


def list_sessions() -> list[dict]:
    result = []
    for f in sorted(_sessions_dir().glob("*.jsonl")):
        lines = f.read_text(encoding="utf-8").strip().splitlines()
        result.append({
            "name": f.stem,
            "turns": len(lines),
            "file": str(f),
        })
    return result


def load_history(session_name: str) -> list[dict]:
    f = _sessions_dir() / f"{session_name}.jsonl"
    if not f.exists():
        return []
    history: list[dict] = []
    for line in f.read_text(encoding="utf-8").strip().splitlines():
        if line:
            history.append(json.loads(line))
    return history


def save_turn(session_name: str, role: str, content: str) -> None:
    f = _sessions_dir() / f"{session_name}.jsonl"
    record = {
        "role": role,
        "content": content,
        "time": datetime.now(timezone.utc).isoformat(),
    }
    with open(f, "a", encoding="utf-8") as fp:
        fp.write(json.dumps(record, ensure_ascii=False) + "\n")


def delete_session(session_name: str) -> bool:
    f = _sessions_dir() / f"{session_name}.jsonl"
    if f.exists():
        f.unlink()
        return True
    return False
