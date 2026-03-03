from pathlib import Path
from jinja2 import Environment, PackageLoader, select_autoescape
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel


def generate_project(project_name: str, options: dict, output_dir: str, console: Console):
    project_path = Path(output_dir) / project_name

    if project_path.exists():
        console.print(f"[red]Error:[/red] Directory [bold]{project_path}[/bold] already exists.")
        return

    env = Environment(
        loader=PackageLoader("pysnap", f"templates/{options['framework']}"),
        autoescape=select_autoescape([]),
        keep_trailing_newline=True,
    )

    context = {
        **options,
        "project_name_slug": project_name.replace("-", "_").replace(" ", "_"),
    }

    template_map = _get_template_map(options)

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
            except Exception as e:
                console.print(f"[yellow]Warning:[/yellow] Could not generate {out_path}: {e}")
            progress.advance(task)

    _print_success(console, project_name, options)


def _get_template_map(options: dict) -> dict:
    db = options["database"]
    mapping = {
        "app/__init__.py.j2":              "app/__init__.py",
        "main.py.j2":                     "app/main.py",
        "core/__init__.py.j2":            "app/core/__init__.py",
        "core/config.py.j2":              "app/core/config.py",
        "api/__init__.py.j2":             "app/api/__init__.py",
        "api/routes/__init__.py.j2":      "app/api/routes/__init__.py",
        "api/routes/health.py.j2":        "app/api/routes/health.py",
        "models/__init__.py.j2":          "app/models/__init__.py",
        "schemas/__init__.py.j2":         "app/schemas/__init__.py",
        "pyproject.toml.j2":              "pyproject.toml",
        ".env.example.j2":                ".env.example",
        ".gitignore.j2":                  ".gitignore",
        "README.md.j2":                   "README.md",
    }
    if db in ("sqlite", "postgresql"):
        mapping["db/__init__.py.j2"] = "app/db/__init__.py"
        mapping["db/base.py.j2"]     = "app/db/base.py"
        mapping["db/session.py.j2"]  = "app/db/session.py"

    if options.get("include_auth"):
        mapping["core/security.py.j2"]      = "app/core/security.py"
        mapping["api/routes/auth.py.j2"]    = "app/api/routes/auth.py"
        mapping["schemas/user.py.j2"]       = "app/schemas/user.py"
        # user model requires a database for SQLAlchemy Base import
        if db in ("sqlite", "postgresql"):
            mapping["models/user.py.j2"]    = "app/models/user.py"

    if options.get("include_tests"):
        mapping["tests/__init__.py.j2"]     = "tests/__init__.py"
        mapping["tests/conftest.py.j2"]     = "tests/conftest.py"
        mapping["tests/test_health.py.j2"]  = "tests/test_health.py"

    if options.get("include_docker"):
        mapping["Dockerfile.j2"]            = "Dockerfile"
        mapping["docker-compose.yml.j2"]    = "docker-compose.yml"
        mapping[".dockerignore.j2"]         = ".dockerignore"

    if options.get("include_ci"):
        mapping[".github/workflows/ci.yml.j2"] = ".github/workflows/ci.yml"

    return mapping


def _print_success(console: Console, project_name: str, options: dict):
    pm = options["package_manager"]
    install_cmd = {"uv": "uv sync", "pip": "pip install -e .", "poetry": "poetry install"}.get(pm, "pip install -e .")
    run_cmd = "uvicorn app.main:app --reload" if options["framework"] == "fastapi" else "python -m app.main"
    console.print()
    console.print(
        Panel(
            f"[bold green]✅ Project [cyan]{project_name}[/cyan] created successfully![/bold green]\n\n"
            f"[bold]Next steps:[/bold]\n"
            f"  [cyan]cd {project_name}[/cyan]\n"
            f"  [cyan]{install_cmd}[/cyan]\n"
            f"  [cyan]{run_cmd}[/cyan]\n\n"
            f"[dim]Happy coding! 🐍[/dim]",
            border_style="green",
        )
    )
