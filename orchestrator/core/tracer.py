from __future__ import annotations

import aiosqlite

from core.models import Trace, TaskStatus

DB_PATH = "trace.db"


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS traces (
                run_id TEXT,
                task_id TEXT PRIMARY KEY,
                agent_type TEXT,
                status TEXT,
                input TEXT,
                output TEXT,
                error TEXT,
                started_at TEXT,
                finished_at TEXT,
                retry_count INTEGER DEFAULT 0,
                parent_task_id TEXT
            )
        """)
        await db.commit()


async def save_trace(trace: Trace) -> None:
    import json
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT OR REPLACE INTO traces
               (run_id, task_id, agent_type, status, input, output, error,
                started_at, finished_at, retry_count, parent_task_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                trace.run_id, trace.task_id, trace.agent_type, trace.status.value,
                json.dumps(trace.input, ensure_ascii=False),
                json.dumps(trace.output, ensure_ascii=False, default=str),
                trace.error, trace.started_at, trace.finished_at,
                trace.retry_count, trace.parent_task_id,
            ),
        )
        await db.commit()


async def get_run_traces(run_id: str) -> list[Trace]:
    import json
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT * FROM traces WHERE run_id = ? ORDER BY started_at", (run_id,)
        )
        rows = await cursor.fetchall()
        return [
            Trace(
                run_id=row[0], task_id=row[1], agent_type=row[2],
                status=TaskStatus(row[3]),
                input=json.loads(row[4]), output=json.loads(row[5]) if row[5] else None,
                error=row[6], started_at=row[7], finished_at=row[8] or "",
                retry_count=row[9] or 0, parent_task_id=row[10],
            )
            for row in rows
        ]
