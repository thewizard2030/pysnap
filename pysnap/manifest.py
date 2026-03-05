"""
Read and write .pysnap.json manifest files.

The manifest is stored in the root of every pysnap-generated project and
records the template name, version, and user choices at scaffold time.
It is used by ``pysnap update`` to re-render infrastructure files.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pysnap.config import MANIFEST_FILENAME, MANIFEST_SCHEMA_VERSION, PYSNAP_VERSION


def write_manifest(
    project_path: Path,
    template: str,
    template_version: str,
    options: dict[str, Any],
    infrastructure_files: list[str],
) -> Path:
    """Write a .pysnap.json manifest to the generated project root.

    Parameters
    ----------
    project_path:
        Root directory of the generated project.
    template:
        Template name (e.g. "fastapi").
    template_version:
        Version string from the template manifest (e.g. "1.0.0").
    options:
        The complete ProjectOptions dict used during generation.
    infrastructure_files:
        List of relative paths (from project root) that are eligible
        for ``pysnap update`` -- i.e. infrastructure-only files.

    Returns
    -------
    Path
        Absolute path to the written manifest file.
    """
    manifest: dict[str, Any] = {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "pysnap_version": PYSNAP_VERSION,
        "template": template,
        "template_version": template_version,
        "options": _serializable_options(options),
        "infrastructure_files": sorted(infrastructure_files),
        "generated_at": datetime.now(tz=timezone.utc).isoformat(),
    }
    dest = project_path / MANIFEST_FILENAME
    dest.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return dest


def read_manifest(project_path: Path) -> dict[str, Any]:
    """Read and parse the .pysnap.json manifest from a project directory.

    Parameters
    ----------
    project_path:
        Root directory of the project (where .pysnap.json lives).

    Returns
    -------
    dict
        Parsed manifest contents.

    Raises
    ------
    FileNotFoundError
        If .pysnap.json does not exist in *project_path*.
    ValueError
        If the file exists but contains invalid JSON.
    """
    manifest_path = project_path / MANIFEST_FILENAME
    if not manifest_path.exists():
        raise FileNotFoundError(
            f"No {MANIFEST_FILENAME} found in {project_path}. "
            "This does not appear to be a pysnap-generated project."
        )
    try:
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Corrupt {MANIFEST_FILENAME}: {exc}") from exc


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _serializable_options(options: dict[str, Any]) -> dict[str, Any]:
    """Return a JSON-serializable copy of *options* (drop derived fields)."""
    skip = {"project_name_slug"}
    return {k: v for k, v in options.items() if k not in skip}
