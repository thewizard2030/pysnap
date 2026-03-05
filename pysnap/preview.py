"""
Pre-generation file tree preview using Rich.
"""

from __future__ import annotations

from typing import Any

import questionary
from rich.console import Console
from rich.tree import Tree


def build_preview_tree(template_map: dict[str, str], options: dict[str, Any]) -> Tree:
    """Build a Rich Tree from the template map with optional file annotations.

    Parameters
    ----------
    template_map:
        Mapping of template filename -> output path (relative to project root).
    options:
        The current ProjectOptions dict (used to annotate optional files).

    Returns
    -------
    rich.tree.Tree
        A Rich Tree ready to render.
    """
    project_name = options.get("project_name", "project")
    tree = Tree(f"[bold cyan]{project_name}/[/bold cyan]")

    # Group output paths by top-level directory
    dirs: dict[str, list[tuple[str, str | None]]] = {}
    root_files: list[tuple[str, str | None]] = []

    for tmpl_name, out_rel in template_map.items():
        annotation = _annotation(out_rel, options)
        parts = out_rel.split("/")
        if len(parts) == 1:
            root_files.append((out_rel, annotation))
        else:
            top = parts[0]
            dirs.setdefault(top, []).append((out_rel, annotation))

    # Root files first
    for path, ann in sorted(root_files):
        _add_leaf(tree, path, ann)

    # Subdirectories
    for dir_name, entries in sorted(dirs.items()):
        subtree = tree.add(f"[bold]{dir_name}/[/bold]")
        for full_path, ann in sorted(entries):
            relative = "/".join(full_path.split("/")[1:])
            _add_leaf(subtree, relative, ann)

    return tree


def show_preview(
    template_map: dict[str, str],
    options: dict[str, Any],
    console: Console,
) -> str:
    """Render the preview tree and prompt the developer.

    Returns
    -------
    str
        One of: "confirm", "back", "cancel".
    """
    tree = build_preview_tree(template_map, options)
    console.print()
    console.print("[bold]Project preview:[/bold]")
    console.print(tree)
    console.print(
        f"\n[dim]{len(template_map)} file(s) will be generated[/dim]\n"
    )

    answer = questionary.select(
        "Proceed?",
        choices=[
            questionary.Choice("Looks good, generate!", value="confirm"),
            questionary.Choice("Go back and change options", value="back"),
            questionary.Choice("Cancel", value="cancel"),
        ],
    ).ask()

    return answer or "cancel"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


_OPTIONAL_ANNOTATIONS = {
    "Dockerfile": "Docker: Yes",
    "docker-compose.yml": "Docker: Yes",
    ".dockerignore": "Docker: Yes",
    ".github/workflows/ci.yml": "CI: Yes",
}

_CONDITION_ANNOTATIONS = {
    "when_docker": "Docker: Yes",
    "when_ci": "CI: Yes",
    "when_auth": "Auth: Yes",
    "when_tests": "Tests: Yes",
}


def _annotation(out_path: str, options: dict[str, Any]) -> str | None:
    # Known fixed-name infrastructure files
    if out_path in _OPTIONAL_ANNOTATIONS:
        return _OPTIONAL_ANNOTATIONS[out_path]
    # Test files
    if out_path.startswith("tests/"):
        return "Tests: Yes"
    # Auth files
    if "auth" in out_path.lower() or "security" in out_path.lower():
        return "Auth: Yes" if options.get("include_auth") else None
    # db files
    if "db" in out_path.lower() or "session" in out_path.lower():
        return f"DB: {options.get('database', 'none')}"
    return None


def _add_leaf(parent: Tree, name: str, annotation: str | None) -> None:
    if annotation:
        parent.add(f"[green]{name}[/green]  [dim]({annotation})[/dim]")
    else:
        parent.add(name)
