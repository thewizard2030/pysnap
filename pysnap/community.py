"""
Community template cloning and validation.

Handles ``pysnap use <url> <project_name>``:
  1. Clone the repository (shallow) to a temp directory.
  2. Validate that it contains a template.json manifest.
  3. Delegate generation to the standard generator pipeline.
  4. Clean up the clone.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def clone_template(url: str, dest: Path) -> None:
    """Shallow-clone *url* into *dest*.

    Parameters
    ----------
    url:
        Git repository URL.
    dest:
        Target directory (must not already exist).

    Raises
    ------
    RuntimeError
        If git is not installed or the clone command fails.
    """
    result = subprocess.run(
        ["git", "clone", "--depth", "1", url, str(dest)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"git clone failed for {url!r}:\n{result.stderr}"
        )


def validate_template(path: Path) -> bool:
    """Return True if *path* is a valid pysnap template directory.

    A valid template must contain a ``template.json`` with at least the
    ``name`` and ``files`` fields.
    """
    manifest_path = path / "template.json"
    if not manifest_path.exists():
        return False
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        return "name" in data and "files" in data
    except Exception:  # noqa: BLE001
        return False


def cleanup_clone(path: Path) -> None:
    """Remove the cloned template directory."""
    if path.exists():
        shutil.rmtree(path, ignore_errors=True)


def use_community_template(
    template_url: str,
    project_name: str,
    options: dict,
    output_dir: str,
    console,
) -> Path | None:
    """Clone a community template and generate a project from it.

    Returns the generated project path or None on failure.
    """
    tmp_dir = Path(tempfile.mkdtemp(prefix="pysnap-clone-"))
    clone_path = tmp_dir / "template"

    try:
        console.print(f"[dim]Cloning {template_url}...[/dim]")
        clone_template(template_url, clone_path)

        if not validate_template(clone_path):
            console.print(
                "[red]Invalid template:[/red] The repository must contain a valid template.json."
            )
            return None

        # Temporarily patch generator to use the cloned template directory
        from pysnap import generator as gen_module

        original_resolve = gen_module._resolve_template_dir

        def _patched_resolve(framework: str) -> Path:
            return clone_path

        gen_module._resolve_template_dir = _patched_resolve  # type: ignore[assignment]
        try:
            result = gen_module.generate_project(project_name, options, output_dir, console)
        finally:
            gen_module._resolve_template_dir = original_resolve  # type: ignore[assignment]

        return result

    except RuntimeError as exc:
        console.print(f"[red]Clone failed:[/red] {exc}")
        return None
    finally:
        cleanup_clone(tmp_dir)
