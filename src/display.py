from __future__ import annotations

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text

console = Console()

BRAND = "AI Upskilling Assistant"


def show_banner() -> None:
    console.print()
    console.print(
        Panel(
            Text(BRAND, style="bold white", justify="center"),
            border_style="bright_cyan",
            padding=(0, 2),
        )
    )
    console.print()


def show_agent_message(text: str) -> None:
    console.print()
    console.print(Markdown(text))
    console.print()


def show_tool_activity(tool_name: str) -> None:
    console.print(f"  [dim]⚙ {tool_name}[/dim]")


def show_error(message: str) -> None:
    console.print(f"\n[bold red]Error:[/bold red] {message}\n")


def show_info(message: str) -> None:
    console.print(f"[dim]{message}[/dim]")


def get_user_input() -> str | None:
    try:
        console.print()
        response = console.input("[bold bright_cyan]>[/bold bright_cyan] ")
        return response.strip()
    except (KeyboardInterrupt, EOFError):
        return None


def show_file_attached(path: str, size_bytes: int) -> None:
    kb = size_bytes / 1024
    console.print(f"  [dim]📎 Attached {path} ({kb:.1f} KB)[/dim]")


def show_goodbye() -> None:
    console.print("\n[dim]Session saved. See you tomorrow.[/dim]\n")


def show_provider_info(info: str) -> None:
    console.print(f"[dim]LLM: {info}[/dim]")
