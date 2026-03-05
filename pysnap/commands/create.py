"""
``pysnap create`` command implementation.

Handles both interactive (TTY) and non-interactive (flags-only) modes.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console

from pysnap.config import DEFAULT_OPTIONS, SUPPORTED_FRAMEWORKS
from pysnap.generator import generate_project

console = Console()


def create_command(
    project_name: Annotated[str, typer.Argument(help="Name of the project directory to create")],
    framework: Annotated[
        Optional[str],
        typer.Option("--framework", "-f", help="Web framework (fastapi, django, flask)"),
    ] = None,
    db: Annotated[
        Optional[str],
        typer.Option("--db", "-d", help="Database (sqlite, postgresql, none)"),
    ] = None,
    auth: Annotated[
        Optional[bool],
        typer.Option("--auth/--no-auth", help="Include JWT authentication"),
    ] = None,
    docker: Annotated[
        Optional[bool],
        typer.Option("--docker/--no-docker", help="Include Dockerfile and docker-compose"),
    ] = None,
    ci: Annotated[
        Optional[bool],
        typer.Option("--ci/--no-ci", help="Include GitHub Actions CI/CD"),
    ] = None,
    pm: Annotated[
        Optional[str],
        typer.Option("--pm", help="Package manager (uv, pip, poetry)"),
    ] = None,
    tests: Annotated[
        Optional[bool],
        typer.Option("--tests/--no-tests", help="Include pytest test suite"),
    ] = None,
    output: Annotated[
        str,
        typer.Option("--output", "-o", help="Output directory"),
    ] = ".",
    no_preview: Annotated[
        bool,
        typer.Option("--no-preview", help="Skip the file tree preview"),
    ] = False,
    no_validate: Annotated[
        bool,
        typer.Option("--no-validate", help="Skip post-generation validation"),
    ] = False,
) -> None:
    """Scaffold a new Python project."""
    # Build initial options dict from flags (None = not specified by user)
    flag_options: dict = {
        "framework": framework,
        "database": db,
        "include_auth": auth,
        "include_docker": docker,
        "include_ci": ci,
        "package_manager": pm,
        "include_tests": tests,
    }

    all_provided = all(v is not None for v in flag_options.values())
    interactive = sys.stdin.isatty() and not all_provided

    if interactive:
        # Import here to avoid hard dependency when running non-interactively
        from pysnap.prompts import ask_project_options

        filled = ask_project_options(flag_options)
        if filled is None:
            raise typer.Abort()
        options = filled
    else:
        # Fill any None values with defaults
        options = {
            k: (v if v is not None else DEFAULT_OPTIONS.get(k))
            for k, v in flag_options.items()
        }

    options["project_name"] = project_name
    options["project_name_slug"] = project_name.replace("-", "_").replace(" ", "_")

    # Validate framework
    known = set(SUPPORTED_FRAMEWORKS) | {"django", "flask"}  # Always include built-ins
    if options["framework"] not in known:
        console.print(f"[red]Unknown framework:[/red] {options['framework']!r}")
        raise typer.Exit(code=1)

    # Show preview (unless skipped)
    if not no_preview and sys.stdout.isatty():
        from pysnap.generator import build_template_map, load_template_manifest
        from pysnap.preview import show_preview

        manifest_data = load_template_manifest(options["framework"])
        template_map = build_template_map(manifest_data, options)
        action = show_preview(template_map, options, console)
        if action == "cancel":
            raise typer.Abort()
        if action == "back":
            # Re-run interactively if possible
            if sys.stdin.isatty():
                from pysnap.prompts import ask_project_options

                refilled = ask_project_options({})
                if refilled is None:
                    raise typer.Abort()
                options.update(refilled)
            # else just proceed

    project_path = generate_project(project_name, options, output, console)
    if project_path is None:
        raise typer.Exit(code=1)

    # Post-generation validation (unless skipped)
    if not no_validate:
        from pysnap.validator import report_validation, validate_syntax

        failures = validate_syntax(project_path)
        report_validation(failures, console)
        if failures:
            raise typer.Exit(code=2)
