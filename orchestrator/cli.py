from __future__ import annotations

import asyncio
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from core.config import OrchestratorConfig, load_config, CONFIG_FILE
from core.session import load_history, save_turn, list_sessions, delete_session
from core.tracer import get_run_traces
from orchestrator import Orchestrator

app = typer.Typer(help="多 Agent 协同编排系统")
console = Console()


@app.command()
def run(
    prompt: str = typer.Argument(..., help="任务提示词"),
    config: str = typer.Option("", "--config", "-c", help="配置文件路径"),
    base_url: str = typer.Option("", "--base-url", "-u", help="API 地址"),
    api_key: str = typer.Option("", "--api-key", "-k", help="API 密钥 (自动保存)"),
    model: str = typer.Option("", "--model", "-m", help="模型名称"),
    provider: str = typer.Option("default", "--provider", "-p", help="provider 名称"),
    session: str = typer.Option("", "--session", "-s", help="会话名称 (保持记忆)"),
    max_retries: int = typer.Option(0, "--retries", "-r", help="最大重试次数"),
) -> None:
    cfg = load_config(config if config else None)
    cfg.apply_overrides(
        base_url=base_url, api_key=api_key, model=model,
        provider=provider if provider != "default" else "",
    )
    if api_key:
        cfg.save()
        console.print(f"[dim]已保存到 {CONFIG_FILE}[/dim]")
    if max_retries > 0:
        cfg.max_retries = max_retries

    tag = f"[{session}] " if session else ""
    console.print(f"[dim]{tag}{cfg.model.provider} / {cfg.model.name}[/dim]")

    async def _run():
        orch = Orchestrator(cfg)
        return await orch.run(prompt, session)

    asyncio.run(_run())


@app.command()
def serve(
    port: int = typer.Option(8080, "--port", "-p", help="HTTP 端口"),
) -> None:
    import webbrowser
    webbrowser.open(f"http://127.0.0.1:{port}")
    from web import start
    start(port)


@app.command()
def trace(run_id: str = typer.Argument(..., help="Run ID")) -> None:
    async def _trace():
        traces = await get_run_traces(run_id)
        if not traces:
            console.print(f"[yellow]未找到 run_id: {run_id}[/yellow]")
            return
        table = Table(title=f"溯源: {run_id}")
        table.add_column("Task ID", style="cyan")
        table.add_column("Agent", style="yellow")
        table.add_column("状态")
        table.add_column("重试")
        table.add_column("输出")
        for t in traces:
            s = "[green]✓[/green]" if t.status.value == "success" else "[red]✗[/red]"
            d = (str(t.output)[:60] if t.output else t.error or "")[:60]
            table.add_row(t.task_id, t.agent_type, s, str(t.retry_count), d)
        console.print(table)
    asyncio.run(_trace())


@app.command()
def sessions() -> None:
    slist = list_sessions()
    if not slist:
        console.print("[dim]暂无会话[/dim]")
        return
    table = Table(title="会话列表")
    table.add_column("名称", style="cyan")
    table.add_column("轮数")
    for s in slist:
        table.add_row(s["name"], str(s["turns"]))
    console.print(table)


@app.command()
def forget(session: str = typer.Argument(..., help="会话名称")) -> None:
    if delete_session(session):
        console.print(f"[green]已删除: {session}[/green]")
    else:
        console.print(f"[yellow]不存在: {session}[/yellow]")


@app.command()
def init(
    path: str = typer.Option("orchestrator.yaml", "--path", "-p", help="输出路径"),
) -> None:
    Path(path).write_text("""\
model:
  provider: default
  name: gpt-4o-mini
max_retries: 3
skills_dirs:
  - ./skills
""", encoding="utf-8")
    console.print(f"[green]配置文件: {path}[/green]")


if __name__ == "__main__":
    app()
