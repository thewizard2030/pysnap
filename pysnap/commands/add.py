"""
``pysnap add`` command -- add boilerplate to an existing project.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console

from pysnap.generator import build_template_map, load_template_manifest

console = Console()

SUPPORTED_COMPONENTS = ["docker", "ci", "auth", "tests"]

COMPONENT_TO_GROUP = {
    "docker": "when_docker",
    "ci": "when_ci",
    "auth": "when_auth",
    "tests": "when_tests",
}


def add_command(
    component: Annotated[
        str,
        typer.Argument(help=f"Component to add: {', '.join(SUPPORTED_COMPONENTS)}"),
    ],
    framework: Annotated[
        Optional[str],
        typer.Option("--framework", "-f", help="Framework (auto-detected from pyproject.toml)"),
    ] = None,
    db: Annotated[
        Optional[str],
        typer.Option("--db", "-d", help="Database (auto-detected from pyproject.toml)"),
    ] = None,
    pm: Annotated[
        Optional[str],
        typer.Option("--pm", help="Package manager"),
    ] = None,
    force: Annotated[
        bool,
        typer.Option("--force", help="Overwrite existing files without asking"),
    ] = False,
) -> None:
    """Add boilerplate to an existing Python project."""
    if component not in SUPPORTED_COMPONENTS:
        console.print(
            f"[red]Unknown component:[/red] {component!r}. "
            f"Choose from: {', '.join(SUPPORTED_COMPONENTS)}"
        )
        raise typer.Exit(code=1)

    project_path = Path.cwd()

    # Auto-detect framework from pyproject.toml if not provided
    detected_framework = framework or _detect_framework(project_path)
    if not detected_framework:
        console.print(
            "[red]Cannot detect framework.[/red] "
            "Run from your project root or specify --framework."
        )
        raise typer.Exit(code=1)

    detected_db = db or _detect_database(project_path)
    detected_pm = pm or _detect_package_manager(project_path)

    options = {
        "framework": detected_framework,
        "database": detected_db or "none",
        "include_auth": component == "auth",
        "include_docker": component == "docker",
        "include_ci": component == "ci",
        "include_tests": component == "tests",
        "package_manager": detected_pm or "pip",
        "project_name": project_path.name,
        "project_name_slug": project_path.name.replace("-", "_"),
    }

    from jinja2 import Environment, FileSystemLoader, select_autoescape
    from pysnap.config import SUPPORTED_FRAMEWORKS

    template_dir = _find_template_dir(detected_framework)
    if not template_dir:
        console.print(f"[red]No template found for framework:[/red] {detected_framework!r}")
        raise typer.Exit(code=1)

    shared_dir = Path(__file__).parent.parent / "_shared"
    search_paths = [str(template_dir)]
    if shared_dir.is_dir():
        search_paths.append(str(shared_dir))

    env = Environment(
        loader=FileSystemLoader(search_paths),
        autoescape=select_autoescape([]),
        keep_trailing_newline=True,
    )
    manifest_data = load_template_manifest(detected_framework)

    group = COMPONENT_TO_GROUP[component]
    group_files: dict[str, str] = manifest_data.get("files", {}).get(group, {})

    if not group_files:
        console.print(f"[yellow]No files to add for component:[/yellow] {component!r}")
        return

    wrote_any = False
    for tmpl_name, out_rel in group_files.items():
        out_path = project_path / out_rel
        if out_path.exists() and not force:
            console.print(
                f"[yellow]Skipping[/yellow] {out_rel} (already exists -- use --force to overwrite)"
            )
            continue
        out_path.parent.mkdir(parents=True, exist_ok=True)
        content = env.get_template(tmpl_name).render(**options)
        out_path.write_text(content, encoding="utf-8")
        console.print(f"[green]  +[/green] {out_rel}")
        wrote_any = True

    if wrote_any:
        console.print(f"\n[bold green]{component}[/bold green] added successfully.")
    else:
        console.print(f"[dim]Nothing to do for {component!r}.[/dim]")


# ---------------------------------------------------------------------------
# Auto-detection helpers
# ---------------------------------------------------------------------------


def _detect_framework(project_path: Path) -> str | None:
    pyproject = project_path / "pyproject.toml"
    if not pyproject.exists():
        return None
    text = pyproject.read_text(encoding="utf-8")
    if "fastapi" in text.lower():
        return "fastapi"
    if "django" in text.lower():
        return "django"
    if "flask" in text.lower():
        return "flask"
    return None


def _detect_database(project_path: Path) -> str | None:
    pyproject = project_path / "pyproject.toml"
    if not pyproject.exists():
        return None
    text = pyproject.read_text(encoding="utf-8")
    if "asyncpg" in text or "psycopg" in text:
        return "postgresql"
    if "aiosqlite" in text or "sqlite" in text.lower():
        return "sqlite"
    return "none"


def _detect_package_manager(project_path: Path) -> str | None:
    if (project_path / "uv.lock").exists():
        return "uv"
    if (project_path / "poetry.lock").exists():
        return "poetry"
    return "pip"


def _find_template_dir(framework: str) -> Path | None:
    base = Path(__file__).parent.parent / "templates" / framework
    return base if base.is_dir() else None
