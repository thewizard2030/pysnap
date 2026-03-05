"""
Plugin discovery for pysnap.

Plugins register themselves via Python entry points.  On install, their
templates and options automatically appear in the create/add flows.

Plugin authors publish a package that declares an entry point in the
``pysnap.plugins`` group.  The entry point must be a callable that
takes no arguments and returns a list of PluginRegistration dicts.

Example pyproject.toml for a plugin:

    [project.entry-points."pysnap.plugins"]
    my-template = "my_package.plugin:register"

Example register() function:

    def register():
        return [
            {
                "type": "framework",
                "name": "my-framework",
                "display_name": "My Framework",
                "template_path": str(Path(__file__).parent / "templates" / "my-framework"),
                "description": "A custom framework template",
            }
        ]
"""

from __future__ import annotations

import importlib.metadata
import warnings
from typing import Any

from pysnap.config import SUPPORTED_DATABASES, SUPPORTED_FRAMEWORKS

_REQUIRED_KEYS = {"type", "name", "display_name", "template_path"}
_VALID_TYPES = {"framework", "database", "addon"}


def discover_plugins() -> list[dict[str, Any]]:
    """Discover and validate all installed pysnap plugins.

    Returns
    -------
    list of plugin registration dicts
        Each dict has at minimum: type, name, display_name, template_path.
    """
    try:
        eps = importlib.metadata.entry_points(group="pysnap.plugins")
    except Exception:  # noqa: BLE001
        return []

    plugins: list[dict[str, Any]] = []
    for ep in eps:
        try:
            register_fn = ep.load()
            registrations = register_fn()
            if not isinstance(registrations, list):
                registrations = [registrations]
            for reg in registrations:
                validated = _validate(reg, ep.name)
                if validated:
                    plugins.append(validated)
        except Exception as exc:  # noqa: BLE001
            warnings.warn(
                f"pysnap plugin '{ep.name}' failed to load: {exc}",
                stacklevel=2,
            )

    return plugins


# ---------------------------------------------------------------------------
# Internal
# ---------------------------------------------------------------------------


def _validate(reg: dict[str, Any], ep_name: str) -> dict[str, Any] | None:
    """Validate a plugin registration dict.  Returns None if invalid."""
    if not isinstance(reg, dict):
        warnings.warn(
            f"Plugin '{ep_name}' returned a non-dict registration.",
            stacklevel=3,
        )
        return None

    missing = _REQUIRED_KEYS - reg.keys()
    if missing:
        warnings.warn(
            f"Plugin '{ep_name}' registration missing required keys: {missing}",
            stacklevel=3,
        )
        return None

    if reg["type"] not in _VALID_TYPES:
        warnings.warn(
            f"Plugin '{ep_name}' has invalid type {reg['type']!r}. "
            f"Must be one of: {_VALID_TYPES}",
            stacklevel=3,
        )
        return None

    # Check for name conflicts with built-in options
    if reg["type"] == "framework" and reg["name"] in SUPPORTED_FRAMEWORKS:
        warnings.warn(
            f"Plugin '{ep_name}' tried to register framework {reg['name']!r} "
            "which conflicts with a built-in framework. Ignoring.",
            stacklevel=3,
        )
        return None

    if reg["type"] == "database" and reg["name"] in SUPPORTED_DATABASES:
        warnings.warn(
            f"Plugin '{ep_name}' tried to register database {reg['name']!r} "
            "which conflicts with a built-in database. Ignoring.",
            stacklevel=3,
        )
        return None

    reg["_plugin_ep"] = ep_name
    return reg
