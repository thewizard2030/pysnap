"""
Shared test fixtures for the pysnap test suite.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from pysnap.main import app


# ---------------------------------------------------------------------------
# Factories
# ---------------------------------------------------------------------------


def default_options(**overrides: Any) -> dict:
    """Return a complete ProjectOptions dict with sensible defaults."""
    base: dict = {
        "project_name": "test-project",
        "framework": "fastapi",
        "database": "sqlite",
        "include_auth": False,
        "include_docker": False,
        "include_ci": False,
        "package_manager": "pip",
        "include_tests": True,
        "project_name_slug": "test_project",
    }
    base.update(overrides)
    # Keep slug in sync if project_name was overridden
    if "project_name" in overrides and "project_name_slug" not in overrides:
        base["project_name_slug"] = overrides["project_name"].replace("-", "_").replace(" ", "_")
    return base


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def cli_runner() -> CliRunner:
    """A Typer CLI runner for invoking pysnap commands in tests."""
    return CliRunner()


@pytest.fixture()
def tmp_project_dir(tmp_path: Path) -> Path:
    """An isolated temporary directory for project generation tests."""
    return tmp_path


@pytest.fixture()
def sample_options() -> dict:
    """A default options dict suitable for most tests."""
    return default_options()
