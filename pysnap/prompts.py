import questionary
from questionary import Style
from typing import Optional

pysnap_style = Style([
    ("qmark",       "fg:#00d700 bold"),
    ("question",    "bold"),
    ("answer",      "fg:#00d7ff bold"),
    ("pointer",     "fg:#00d700 bold"),
    ("highlighted", "fg:#00d700 bold"),
    ("selected",    "fg:#00d7ff"),
    ("separator",   "fg:#6c6c6c"),
    ("instruction", "fg:#6c6c6c"),
])


def ask_project_options(project_name: str) -> Optional[dict]:
    """Interactively gather project configuration from the user."""
    try:
        framework = questionary.select(
            "Framework:",
            choices=["FastAPI", "Flask", "Django"],
            default="FastAPI",
            style=pysnap_style,
        ).ask()
        if not framework:
            return None

        database = questionary.select(
            "Database:",
            choices=["SQLite", "PostgreSQL", "None"],
            default="SQLite",
            style=pysnap_style,
        ).ask()
        if database is None:
            return None

        include_auth = questionary.confirm(
            "Include JWT auth?", default=False, style=pysnap_style
        ).ask()
        if include_auth is None:
            return None

        include_docker = questionary.confirm(
            "Include Docker?", default=True, style=pysnap_style
        ).ask()
        if include_docker is None:
            return None

        include_ci = questionary.confirm(
            "Include GitHub Actions CI/CD?", default=True, style=pysnap_style
        ).ask()
        if include_ci is None:
            return None

        package_manager = questionary.select(
            "Package manager:",
            choices=["uv", "pip", "poetry"],
            default="uv",
            style=pysnap_style,
        ).ask()
        if not package_manager:
            return None

        include_tests = questionary.confirm(
            "Include pytest tests?", default=True, style=pysnap_style
        ).ask()
        if include_tests is None:
            return None

        return {
            "project_name": project_name,
            "framework": framework.lower(),
            "database": database.lower(),
            "include_auth": include_auth,
            "include_docker": include_docker,
            "include_ci": include_ci,
            "package_manager": package_manager,
            "include_tests": include_tests,
        }
    except KeyboardInterrupt:
        return None
