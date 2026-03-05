"""
Project generation engine.

Renders Jinja2 templates into the target project directory using a
manifest-driven file mapping.  The mapping comes from each framework
template's ``template.json`` rather than being hard-coded, so new
frameworks can be added without touching this module.
"""

from __future__ import annotations

import atexit
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from pysnap.config import (
    INFRASTRUCTURE_FILE_GROUPS,
    PYSNAP_VERSION,
)
from pysnap.manifest import write_manifest


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def generate_project(
    project_name: str,
    options: dict[str, Any],
    output_dir: str,
    console: Console,
) -> Path | None:
    """Scaffold a new project from a template into *output_dir/project_name*.

    Returns the generated project path on success, or ``None`` if the
    directory already exists.
    """
    project_path = Path(output_dir) / project_name

    if project_path.exists():
        console.print(
            f"[red]Error:[/red] Directory [bold]{project_path}[/bold] already exists."
        )
        return None

    # Register cleanup so Ctrl-C leaves no partial project behind.
    _register_cleanup(project_path)

    template_dir = _resolve_template_dir(options["framework"])
    manifest_data = _load_manifest(template_dir)
    template_map = _build_template_map(manifest_data, options)
    infrastructure_files = _collect_infrastructure_files(manifest_data, options)

    shared_dir = Path(__file__).parent / "_shared"
    search_paths = [str(template_dir)]
    if shared_dir.is_dir():
        search_paths.append(str(shared_dir))

    env = Environment(
        loader=FileSystemLoader(search_paths),
        autoescape=select_autoescape([]),
        keep_trailing_newline=True,
    )

    context = {
        **options,
        "project_name_slug": project_name.replace("-", "_").replace(" ", "_"),
    }

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task("[green]Generating project...", total=len(template_map))
            for tmpl_name, out_path in template_map.items():
                full_out = project_path / out_path
                full_out.parent.mkdir(parents=True, exist_ok=True)
                try:
                    content = env.get_template(tmpl_name).render(**context)
                    full_out.write_text(content, encoding="utf-8")
                except Exception as exc:
                    console.print(
                        f"[yellow]Warning:[/yellow] Could not generate {out_path}: {exc}"
                    )
                progress.advance(task)

        _write_project_manifest(
            project_path=project_path,
            manifest_data=manifest_data,
            options=options,
            infrastructure_files=infrastructure_files,
        )

        _print_success(console, project_name, options)

        # Cleanup no longer needed -- generation succeeded.
        _cancel_cleanup()

    except KeyboardInterrupt:
        # Cleanup fires via atexit; we just exit cleanly.
        console.print("\n[yellow]Cancelled -- cleaning up partial project...[/yellow]")
        sys.exit(130)

    return project_path


def load_template_manifest(framework: str) -> dict[str, Any]:
    """Load the template.json manifest for *framework*."""
    return _load_manifest(_resolve_template_dir(framework))


def build_template_map(manifest_data: dict[str, Any], options: dict[str, Any]) -> dict[str, str]:
    """Public wrapper around the internal template-map builder."""
    return _build_template_map(manifest_data, options)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

_cleanup_path: Path | None = None


def _register_cleanup(project_path: Path) -> None:
    global _cleanup_path
    _cleanup_path = project_path
    atexit.register(_atexit_cleanup)


def _cancel_cleanup() -> None:
    global _cleanup_path
    _cleanup_path = None


def _atexit_cleanup() -> None:
    global _cleanup_path
    if _cleanup_path is not None and _cleanup_path.exists():
        shutil.rmtree(_cleanup_path, ignore_errors=True)


def _resolve_template_dir(framework: str) -> Path:
    """Return the absolute path to the Jinja2 template directory for *framework*."""
    here = Path(__file__).parent
    template_dir = here / "templates" / framework
    if not template_dir.is_dir():
        raise FileNotFoundError(
            f"No template directory found for framework '{framework}' "
            f"(expected {template_dir})."
        )
    return template_dir


def _load_manifest(template_dir: Path) -> dict[str, Any]:
    """Parse template.json from *template_dir*."""
    manifest_path = template_dir / "template.json"
    if not manifest_path.exists():
        raise FileNotFoundError(
            f"Template manifest not found: {manifest_path}. "
            "Check that the template directory contains a template.json."
        )
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def _build_template_map(
    manifest_data: dict[str, Any],
    options: dict[str, Any],
) -> dict[str, str]:
    """Evaluate the manifest's condition groups and return the active file mapping."""
    files = manifest_data.get("files", {})
    mapping: dict[str, str] = {}

    for group, group_files in files.items():
        if _group_active(group, options):
            mapping.update(group_files)

    return mapping


def _group_active(group: str, options: dict[str, Any]) -> bool:
    """Return True if a condition group should be included given *options*."""
    db_selected = options.get("database", "none") != "none"
    auth_selected = bool(options.get("include_auth"))

    conditions: dict[str, bool] = {
        "always": True,
        "when_database": db_selected,
        "when_auth": auth_selected,
        "when_auth_and_database": auth_selected and db_selected,
        "when_docker": bool(options.get("include_docker")),
        "when_tests": bool(options.get("include_tests")),
        "when_ci": bool(options.get("include_ci")),
    }
    return conditions.get(group, False)


def _collect_infrastructure_files(
    manifest_data: dict[str, Any],
    options: dict[str, Any],
) -> list[str]:
    """Return relative output paths of infrastructure-only template files."""
    files = manifest_data.get("files", {})
    infra: list[str] = []
    for group in INFRASTRUCTURE_FILE_GROUPS:
        if _group_active(group, options):
            infra.extend(files.get(group, {}).values())
    return infra


def _write_project_manifest(
    project_path: Path,
    manifest_data: dict[str, Any],
    options: dict[str, Any],
    infrastructure_files: list[str],
) -> None:
    write_manifest(
        project_path=project_path,
        template=manifest_data["name"],
        template_version=manifest_data.get("version", "unknown"),
        options=options,
        infrastructure_files=infrastructure_files,
    )


def _print_success(console: Console, project_name: str, options: dict[str, Any]) -> None:
    pm = options["package_manager"]
    install_cmd = {
        "uv": "uv sync",
        "pip": 'pip install -e ".[dev]"',
        "poetry": "poetry install",
    }.get(pm, 'pip install -e ".[dev]"')

    framework = options["framework"]
    run_cmd = {
        "fastapi": "uvicorn app.main:app --reload",
        "django": "python manage.py runserver",
        "flask": "flask --app app run --debug",
    }.get(framework, "python -m app")

    console.print()
    console.print(
        Panel(
            f"[bold green]Project [cyan]{project_name}[/cyan] created successfully![/bold green]\n\n"
            f"[bold]Next steps:[/bold]\n"
            f"  [cyan]cd {project_name}[/cyan]\n"
            f"  [cyan]{install_cmd}[/cyan]\n"
            f"  [cyan]{run_cmd}[/cyan]\n\n"
            f"[dim]Run [white]pysnap update[/white] later to pull in template improvements.[/dim]",
            border_style="green",
        )
    )
