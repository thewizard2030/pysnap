"""
snapstack -- scaffold Python backend projects in seconds.

Entry point for the Typer CLI application.
"""

from __future__ import annotations

from typing import Optional

import typer
from rich.console import Console

from pysnap import __version__

app = typer.Typer(
    name="snapstack",
    help="The create-next-app experience for Python backend projects.",
    add_completion=False,
    pretty_exceptions_enable=False,
)

console = Console()


def _version_callback(value: bool) -> None:
    if value:
        console.print(f"snapstack {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        "-v",
        help="Show snapstack version and exit.",
        callback=_version_callback,
        is_eager=True,
    ),
) -> None:
    """snapstack -- scaffold Python backend projects in seconds."""


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

from pysnap.commands.create import create_command  # noqa: E402

app.command(name="create", help="Scaffold a new Python project.")(create_command)


# ---------------------------------------------------------------------------
# Subcommand groups (registered in their own modules)
# ---------------------------------------------------------------------------

from pysnap.commands.templates_cmd import templates_app  # noqa: E402
from pysnap.commands.add import add_command  # noqa: E402
from pysnap.commands.update import update_command  # noqa: E402

app.add_typer(templates_app, name="templates")
app.command(name="add", help="Add boilerplate to an existing project.")(add_command)
app.command(name="update", help="Update infrastructure files in a pysnap project.")(update_command)
