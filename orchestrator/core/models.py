from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class AgentTool(BaseModel):
    name: str
    description: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class SubTask(BaseModel):
    task_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    agent_type: str
    description: str
    context: dict[str, Any] = Field(default_factory=dict)
    depends_on: list[str] = Field(default_factory=list)
    previous_error: str | None = None
    retry_count: int = 0


class SubResult(BaseModel):
    task_id: str
    agent_type: str
    status: TaskStatus
    output: Any = None
    error: str | None = None
    started_at: str = ""
    finished_at: str = ""
    token_usage: int = 0


class TaskPlan(BaseModel):
    run_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    prompt: str
    tasks: list[SubTask]
    max_retries: int = 3
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class Trace(BaseModel):
    run_id: str
    task_id: str
    agent_type: str
    status: TaskStatus
    input: dict[str, Any]
    output: Any = None
    error: str | None = None
    started_at: str
    finished_at: str = ""
    retry_count: int = 0
    parent_task_id: str | None = None


class CacheEntry(BaseModel):
    embedding: list[float]
    payload: dict[str, Any]
    similarity: float = 0.0
