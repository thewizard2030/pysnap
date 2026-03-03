import typer
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint
from pysnap.prompts import ask_project_options
from pysnap.generator import generate_project

app = typer.Typer(
    name="pysnap",
    help="🐍 pysnap — The create-next-app experience for Python",
    add_completion=False,
)
console = Console()


def version_callback(value: bool):
    if value:
        from pysnap import __version__
        rprint(f"[bold green]pysnap[/bold green] version [cyan]{__version__}[/cyan]")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        None, "--version", "-v", callback=version_callback,
        is_eager=True, help="Show version"
    ),
):
    pass


@app.command()
def create(
    project_name: str = typer.Argument(..., help="Name of the project to create"),
    output_dir: str = typer.Option(".", "--output", "-o", help="Output directory"),
):
    """Create a new Python project with zero config."""
    console.print(
        Panel.fit(
            "[bold green]🐍 pysnap[/bold green] — Python project scaffolder\n"
            "[dim]The create-next-app experience for Python[/dim]",
            border_style="green",
        )
    )
    console.print()

    options = ask_project_options(project_name)
    if options is None:
        console.print("[yellow]Cancelled.[/yellow]")
        raise typer.Exit()

    generate_project(project_name, options, output_dir, console)
