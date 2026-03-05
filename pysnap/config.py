"""
pysnap internal configuration constants.

This module is the single source of truth for all pysnap-wide defaults,
supported option sets, and external service URLs. Never import user-facing
constants from here -- use it only for internal logic.
"""

from __future__ import annotations

__all__ = [
    "PYSNAP_VERSION",
    "REGISTRY_URL",
    "REGISTRY_CACHE_TTL_SECONDS",
    "REGISTRY_CACHE_PATH",
    "PLUGIN_ENTRY_POINT_GROUP",
    "SUPPORTED_FRAMEWORKS",
    "SUPPORTED_DATABASES",
    "SUPPORTED_PACKAGE_MANAGERS",
    "DEFAULT_OPTIONS",
    "MANIFEST_SCHEMA_VERSION",
    "MANIFEST_FILENAME",
    "INFRASTRUCTURE_FILE_GROUPS",
]

from pathlib import Path

PYSNAP_VERSION: str = "1.0.0"

# Community template registry
REGISTRY_URL: str = (
    "https://raw.githubusercontent.com/pysnap-dev/pysnap/main/registry/templates.json"
)
REGISTRY_CACHE_TTL_SECONDS: int = 3600  # 1 hour
REGISTRY_CACHE_PATH: Path = Path.home() / ".cache" / "pysnap" / "registry.json"

# Plugin discovery
PLUGIN_ENTRY_POINT_GROUP: str = "pysnap.plugins"

# Built-in framework names and display names
SUPPORTED_FRAMEWORKS: dict[str, str] = {
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
}

# Built-in database names and display names
SUPPORTED_DATABASES: dict[str, str] = {
    "sqlite": "SQLite",
    "postgresql": "PostgreSQL",
    "none": "None",
}

# Supported package managers
SUPPORTED_PACKAGE_MANAGERS: list[str] = ["uv", "pip", "poetry"]

# Default option values (used for non-interactive mode when flag is omitted)
DEFAULT_OPTIONS: dict = {
    "framework": "fastapi",
    "database": "sqlite",
    "include_auth": False,
    "include_docker": True,
    "include_ci": True,
    "package_manager": "uv",
    "include_tests": True,
}

# .pysnap.json manifest
MANIFEST_SCHEMA_VERSION: str = "1.0"
MANIFEST_FILENAME: str = ".pysnap.json"

# Template condition groups that map to infrastructure files eligible for `pysnap update`
INFRASTRUCTURE_FILE_GROUPS: list[str] = [
    "when_docker",
    "when_ci",
]
