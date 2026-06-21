from __future__ import annotations

import pytest
import tempfile
import os
from core.tracer import init_db, save_trace, get_run_traces, DB_PATH as _DB_PATH
from core.models import Trace, TaskStatus


@pytest.fixture(autouse=True)
def _temp_db(monkeypatch):
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    monkeypatch.setattr("core.tracer.DB_PATH", path)
    yield
    try:
        os.unlink(path)
    except OSError:
        pass


@pytest.mark.asyncio
async def test_init_and_save_trace():
    await init_db()
    trace = Trace(
        run_id="run1", task_id="task1", agent_type="test",
        status=TaskStatus.SUCCESS,
        input={"desc": "hello"},
        output="world",
        started_at="2025-01-01T00:00:00",
        finished_at="2025-01-01T00:01:00",
    )
    await save_trace(trace)


@pytest.mark.asyncio
async def test_get_run_traces():
    await init_db()
    t1 = Trace(
        run_id="run2", task_id="t1", agent_type="a",
        status=TaskStatus.SUCCESS, input={"x": 1}, output="ok",
        started_at="2025-01-01T00:00:00",
    )
    t2 = Trace(
        run_id="run2", task_id="t2", agent_type="b",
        status=TaskStatus.FAILED, input={"x": 2}, error="err",
        started_at="2025-01-01T00:01:00",
    )
    await save_trace(t1)
    await save_trace(t2)

    traces = await get_run_traces("run2")
    assert len(traces) == 2
    assert traces[0].task_id == "t1"
    assert traces[1].task_id == "t2"


@pytest.mark.asyncio
async def test_no_traces_for_unknown_run():
    await init_db()
    traces = await get_run_traces("nonexistent")
    assert traces == []
