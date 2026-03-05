"""
``pysnap update`` command -- update infrastructure files in a pysnap project.
"""

from __future__ import annotations

import difflib
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.syntax import Syntax

from pysnap.manifest import read_manifest

console = Console()


def update_command(
    accept_all: Annotated[
        bool,
        typer.Option("--accept-all", help="Accept all updates without confirmation"),
    ] = False,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Show diffs without writing changes"),
    ] = False,
) -> None:
    """Update infrastructure files in a pysnap-generated project."""
    project_path = Path.cwd()

    try:
        manifest = read_manifest(project_path)
    except FileNotFoundError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1)

    template_name = manifest.get("template", "")
    original_options = manifest.get("options", {})
    infrastructure_files: list[str] = manifest.get("infrastructure_files", [])

    if not infrastructure_files:
        console.print("[green]No infrastructure files to update.[/green]")
        return

    # Re-render infrastructure files from current template
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    from pysnap.generator import load_template_manifest

    try:
        manifest_data = load_template_manifest(template_name)
    except FileNotFoundError as exc:
        console.print(f"[red]Template not found:[/red] {exc}")
        raise typer.Exit(code=1)

    template_dir = Path(__file__).parent.parent / "templates" / template_name
    shared_dir = Path(__file__).parent.parent / "_shared"
    search_paths = [str(template_dir)]
    if shared_dir.is_dir():
        search_paths.append(str(shared_dir))

    env = Environment(
        loader=FileSystemLoader(search_paths),
        autoescape=select_autoescape([]),
        keep_trailing_newline=True,
    )

    context = {**original_options}
    context["project_name_slug"] = original_options.get("project_name", "").replace("-", "_")

    # Build reverse map: output_path -> template_name
    all_files = manifest_data.get("files", {})
    output_to_template: dict[str, str] = {}
    for group_files in all_files.values():
        for tmpl, out in group_files.items():
            output_to_template[out] = tmpl

    changed = 0
    no_change = 0

    for out_rel in infrastructure_files:
        tmpl_name = output_to_template.get(out_rel)
        if not tmpl_name:
            continue

        try:
            rendered = env.get_template(tmpl_name).render(**context)
        except Exception as exc:
            console.print(f"[yellow]Warning:[/yellow] Could not render {out_rel}: {exc}")
            continue

        current_path = project_path / out_rel
        if current_path.exists():
            current = current_path.read_text(encoding="utf-8")
        else:
            current = ""

        if current == rendered:
            no_change += 1
            continue

        # Show diff
        diff = list(difflib.unified_diff(
            current.splitlines(keepends=True),
            rendered.splitlines(keepends=True),
            fromfile=f"current/{out_rel}",
            tofile=f"updated/{out_rel}",
        ))

        console.print(f"\n[bold cyan]{out_rel}[/bold cyan]")
        console.print(Syntax("".join(diff), "diff", theme="monokai", line_numbers=False))

        if dry_run:
            changed += 1
            continue

        should_write = accept_all
        if not should_write:
            import questionary
            answer = questionary.confirm(f"Apply update to {out_rel}?", default=True).ask()
            should_write = bool(answer)

        if should_write:
            current_path.parent.mkdir(parents=True, exist_ok=True)
            current_path.write_text(rendered, encoding="utf-8")
            console.print(f"[green]  Updated[/green] {out_rel}")
            changed += 1

    if dry_run:
        console.print(f"\n[dim]Dry run: {changed} file(s) would change, {no_change} unchanged.[/dim]")
    else:
        console.print(f"\n[green]Done.[/green] {changed} file(s) updated, {no_change} unchanged.")
