"""
Post-generation validation.

Checks that all generated .py files are syntactically valid and optionally
runs pytest in the generated project directory.
"""

from __future__ import annotations

import py_compile
import subprocess
import sys
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.panel import Panel


def validate_syntax(project_path: Path) -> list[tuple[str, str]]:
    """Run py_compile on every .py file in *project_path*.

    Returns
    -------
    list of (relative_path, error_message)
        Empty list means all files are valid.
    """
    failures: list[tuple[str, str]] = []
    for py_file in sorted(project_path.rglob("*.py")):
        try:
            py_compile.compile(str(py_file), doraise=True)
        except py_compile.PyCompileError as exc:
            rel = str(py_file.relative_to(project_path))
            failures.append((rel, str(exc)))
    return failures


def validate_tests(project_path: Path) -> tuple[bool, str]:
    """Run pytest in *project_path* if a tests/ directory exists.

    Returns
    -------
    (passed, output)
    """
    tests_dir = project_path / "tests"
    if not tests_dir.exists():
        return True, "No tests directory found -- skipping pytest."

    result = subprocess.run(
        [sys.executable, "-m", "pytest", str(tests_dir), "--tb=short", "-q"],
        capture_output=True,
        text=True,
        cwd=str(project_path),
    )
    output = result.stdout + result.stderr
    return result.returncode == 0, output


def report_validation(
    failures: list[tuple[str, str]],
    console: Console,
    test_result: tuple[bool, str] | None = None,
) -> None:
    """Render validation results using Rich panels."""
    if not failures and (test_result is None or test_result[0]):
        console.print(
            Panel(
                "[bold green]Validation passed[/bold green] -- all generated .py files are valid.",
                border_style="green",
            )
        )
        return

    if failures:
        details = "\n".join(f"  [red]{path}[/red]: {msg}" for path, msg in failures)
        console.print(
            Panel(
                f"[bold red]Syntax validation failed[/bold red]\n\n{details}",
                border_style="red",
            )
        )

    if test_result is not None and not test_result[0]:
        console.print(
            Panel(
                f"[bold red]Tests failed[/bold red]\n\n{test_result[1]}",
                border_style="red",
            )
        )
