from __future__ import annotations

import pytest
from core.models import SubTask, SubResult, TaskPlan, TaskStatus, Trace


def test_subtask_defaults():
    t = SubTask(agent_type="test", description="do something")
    assert len(t.task_id) == 12
    assert t.agent_type == "test"
    assert t.depends_on == []
    assert t.retry_count == 0


def test_subtask_with_deps():
    t = SubTask(agent_type="code", description="write test", depends_on=["task_1"])
    assert "task_1" in t.depends_on


def test_subresult_status():
    r = SubResult(task_id="t1", agent_type="test", status=TaskStatus.SUCCESS, output="done")
    assert r.status == TaskStatus.SUCCESS
    assert r.output == "done"


def test_taskplan_creates_tasks():
    tasks = [
        SubTask(agent_type="a", description="task 1"),
        SubTask(agent_type="b", description="task 2"),
    ]
    plan = TaskPlan(prompt="test", tasks=tasks)
    assert len(plan.tasks) == 2
    assert plan.max_retries == 3


def test_taskplan_defaults():
    plan = TaskPlan(prompt="hello", tasks=[], max_retries=5)
    assert plan.max_retries == 5
    assert plan.prompt == "hello"


def test_trace_creation():
    t = Trace(
        run_id="r1", task_id="t1", agent_type="test",
        status=TaskStatus.SUCCESS,
        input={"description": "test"},
        output="result",
        started_at="2025-01-01T00:00:00",
        retry_count=1,
    )
    assert t.run_id == "r1"
    assert t.retry_count == 1
