"""
``pysnap templates`` subcommand group.

Provides ``pysnap templates list`` and ``pysnap templates search``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.table import Table

templates_app = typer.Typer(
    name="templates",
    help="Browse available project templates.",
    add_completion=False,
)

console = Console()


@templates_app.command(name="list")
def templates_list() -> None:
    """List all available templates (built-in + plugins)."""
    rows = _collect_builtin_templates()

    # Merge plugin templates
    try:
        from pysnap.plugins import discover_plugins
        for plugin in discover_plugins():
            if plugin.get("type") == "framework":
                rows.append({
                    "name": plugin["name"],
                    "display_name": plugin.get("display_name", plugin["name"]),
                    "description": plugin.get("description", ""),
                    "source": plugin.get("_plugin_name", "Plugin"),
                })
    except Exception:  # noqa: BLE001
        pass

    table = Table(title="Available Templates", show_header=True, header_style="bold cyan")
    table.add_column("Name", style="bold")
    table.add_column("Framework")
    table.add_column("Description")
    table.add_column("Source", style="dim")

    for row in rows:
        table.add_row(
            row["name"],
            row.get("display_name", row["name"]),
            row.get("description", ""),
            row.get("source", "Built-in"),
        )

    console.print(table)


@templates_app.command(name="search")
def templates_search(
    keyword: Annotated[str, typer.Argument(help="Search keyword")],
    framework: Annotated[
        Optional[str],
        typer.Option("--framework", "-f", help="Filter by framework"),
    ] = None,
) -> None:
    """Search the community template registry."""
    from pysnap.registry import fetch_registry, search_registry

    console.print(f"[dim]Searching community registry for [bold]{keyword!r}[/bold]...[/dim]")

    try:
        entries = fetch_registry()
    except Exception as exc:
        console.print(f"[red]Error fetching registry:[/red] {exc}")
        raise typer.Exit(code=1)

    results = search_registry(entries, keyword, framework=framework)

    if not results:
        console.print("[yellow]No templates found matching your search.[/yellow]")
        return

    table = Table(
        title=f"Community Templates -- '{keyword}'",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Name", style="bold")
    table.add_column("Description")
    table.add_column("Framework")
    table.add_column("Stars", justify="right")
    table.add_column("Author", style="dim")

    for entry in results:
        table.add_row(
            entry.get("name", ""),
            entry.get("description", ""),
            entry.get("framework", ""),
            str(entry.get("stars", 0)),
            entry.get("author", ""),
        )

    console.print(table)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _collect_builtin_templates() -> list[dict]:
    """Scan built-in template directories for template.json manifests."""
    templates_dir = Path(__file__).parent.parent / "templates"
    rows: list[dict] = []
    if not templates_dir.is_dir():
        return rows
    for framework_dir in sorted(templates_dir.iterdir()):
        manifest_path = framework_dir / "template.json"
        if manifest_path.exists():
            try:
                data = json.loads(manifest_path.read_text(encoding="utf-8"))
                rows.append({
                    "name": data.get("name", framework_dir.name),
                    "display_name": data.get("display_name", framework_dir.name),
                    "description": data.get("description", ""),
                    "source": "Built-in",
                })
            except Exception:  # noqa: BLE001
                pass
    return rows
