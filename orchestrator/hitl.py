from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG: dict[str, Any] = {
    "confirm_all": False,
    "whitelist": [],
}

_config: dict[str, Any] | None = None


def load_config(path: str | None = None) -> dict[str, Any]:
    global _config
    if _config is not None:
        return _config

    search_paths = [
        Path(path) if path else None,
        Path(".orchestrator/hitl.yaml"),
        Path.home() / ".orchestrator" / "hitl.yaml",
    ]

    for p in search_paths:
        if p and p.exists():
            _config = yaml.safe_load(p.read_text(encoding="utf-8")) or DEFAULT_CONFIG
            return _config

    _config = DEFAULT_CONFIG
    return _config


def needs_confirmation(action: str) -> bool:
    config = load_config()
    if action in config.get("whitelist", []):
        return False
    return config.get("confirm_all", False)
