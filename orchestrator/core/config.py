from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field

CONFIG_DIR = Path.home() / ".orchestrator"
CONFIG_FILE = CONFIG_DIR / "config.yaml"


def _ensure_dir() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def _resolve_env(value: str) -> str:
    if value.startswith("${") and value.endswith("}"):
        return os.environ.get(value[2:-1], "")
    return value


class ProviderConfig(BaseModel):
    api_key: str = ""
    base_url: str = ""

    def resolve_api_key(self) -> str:
        return _resolve_env(self.api_key)

    def resolve_base_url(self) -> str:
        return _resolve_env(self.base_url)


class ModelConfig(BaseModel):
    provider: str = ""
    name: str = ""
    temperature: float = 0.7


class HITLConfig(BaseModel):
    confirm_all: bool = False
    whitelist: list[str] = Field(default_factory=list)


class OrchestratorConfig(BaseModel):
    model: ModelConfig = Field(default_factory=ModelConfig)
    providers: dict[str, ProviderConfig] = Field(default_factory=dict)
    hitl: HITLConfig = Field(default_factory=HITLConfig)
    max_retries: int = 3
    context_limit: int = 32000
    skills_dirs: list[str] = Field(default_factory=lambda: ["./skills"])
    cache_threshold: float = 0.92

    def get_provider(self, name: str = "") -> ProviderConfig:
        return self.providers.get(name, ProviderConfig())

    def apply_overrides(
        self,
        base_url: str = "",
        api_key: str = "",
        model: str = "",
        provider: str = "",
    ) -> None:
        if model:
            self.model.name = model
        if provider:
            self.model.provider = provider
        if base_url and provider:
            self.providers.setdefault(provider, ProviderConfig())
            self.providers[provider].base_url = base_url
        if api_key and provider:
            self.providers.setdefault(provider, ProviderConfig())
            self.providers[provider].api_key = api_key

    def save(self, path: str | Path | None = None) -> Path:
        p = Path(path) if path else CONFIG_FILE
        _ensure_dir()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(yaml.dump(self.model_dump(exclude_defaults=True), allow_unicode=True), encoding="utf-8")
        return p

    @classmethod
    def from_yaml(cls, path: str | Path) -> OrchestratorConfig:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"Config not found: {p}")
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        return cls.model_validate(data)


def load_config(path: str | None = None) -> OrchestratorConfig:
    if path:
        return OrchestratorConfig.from_yaml(path)
    # 基础：保存的配置 (~/.orchestrator/config.yaml)
    cfg = OrchestratorConfig()
    if CONFIG_FILE.exists():
        cfg = OrchestratorConfig.from_yaml(CONFIG_FILE)
    local = Path("orchestrator.yaml")
    if local.exists():
        local_cfg = OrchestratorConfig.from_yaml(local)
        # 只在基础配置缺失时才用本地覆盖
        if not cfg.model.provider and local_cfg.model.provider:
            cfg.model = local_cfg.model
        for k, v in local_cfg.providers.items():
            cfg.providers.setdefault(k, v)
        if local_cfg.max_retries and not cfg.max_retries:
            cfg.max_retries = local_cfg.max_retries
    return cfg
