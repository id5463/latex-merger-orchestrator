from __future__ import annotations

from core.config import OrchestratorConfig


def test_config_defaults():
    cfg = OrchestratorConfig()
    assert cfg.model.name == ""
    assert cfg.model.provider == ""
    assert cfg.max_retries == 3
    assert "agents" not in cfg.model_dump()


def test_apply_overrides():
    cfg = OrchestratorConfig()
    cfg.apply_overrides(
        base_url="https://api.deepseek.com/v1",
        api_key="sk-test",
        model="deepseek-v3",
        provider="deepseek",
    )
    assert cfg.model.name == "deepseek-v3"
    assert cfg.model.provider == "deepseek"
    assert cfg.providers["deepseek"].base_url == "https://api.deepseek.com/v1"
    assert cfg.providers["deepseek"].api_key == "sk-test"
