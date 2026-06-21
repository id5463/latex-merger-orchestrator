from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def print_header(text: str) -> None:
    console.print(f"[bold green]{text}[/bold green]")


def print_task(task_id: str, agent_type: str, description: str) -> None:
    agent_color = {"research": "cyan", "code": "yellow", "file": "magenta"}.get(agent_type, "white")
    console.print(f"  [dim]├─[/dim] [{agent_color}]{task_id}[/{agent_color}] "
                  f"([{agent_color}]{agent_type}[/{agent_color}]) {description[:80]}")


def print_result(task_id: str, status: str, details: str = "") -> None:
    icon = {"success": "[green]✓[/green]", "failed": "[red]✗[/red]"}.get(status, "[yellow]?[/yellow]")
    console.print(f"  [dim]│[/dim]  {icon} [bold]{task_id}[/bold] {details}")


def print_summary(run_id: str, elapsed: float, total_tokens: int, success: int, failed: int) -> None:
    table = Table(title="执行摘要")
    table.add_column("指标", style="cyan")
    table.add_column("值", style="green")
    table.add_row("Run ID", run_id)
    table.add_row("耗时", f"{elapsed:.1f}s")
    table.add_row("Token 消耗", str(total_tokens))
    table.add_row("成功", str(success))
    table.add_row("失败", str(failed))
    console.print(table)
