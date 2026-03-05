"""
Tests for pysnap/generator.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pysnap.config import MANIFEST_FILENAME
from pysnap.generator import build_template_map, generate_project, load_template_manifest
from rich.console import Console


class TestLoadTemplateManifest:
    def test_fastapi_manifest_loads(self) -> None:
        data = load_template_manifest("fastapi")
        assert data["name"] == "fastapi"
        assert "files" in data
        assert "always" in data["files"]

    def test_unknown_framework_raises(self) -> None:
        with pytest.raises(FileNotFoundError):
            load_template_manifest("nonexistent-framework")


class TestBuildTemplateMap:
    def _fastapi_manifest(self) -> dict:
        return load_template_manifest("fastapi")

    def test_always_files_always_included(self) -> None:
        options = {
            "framework": "fastapi",
            "database": "none",
            "include_auth": False,
            "include_docker": False,
            "include_tests": False,
            "include_ci": False,
        }
        mapping = build_template_map(self._fastapi_manifest(), options)
        # Core files must be present
        assert "app/main.py" in mapping.values()
        assert "pyproject.toml" in mapping.values()

    def test_database_files_excluded_when_none(self) -> None:
        options = {
            "framework": "fastapi",
            "database": "none",
            "include_auth": False,
            "include_docker": False,
            "include_tests": False,
            "include_ci": False,
        }
        mapping = build_template_map(self._fastapi_manifest(), options)
        assert "app/db/session.py" not in mapping.values()

    def test_database_files_included_when_selected(self) -> None:
        options = {
            "framework": "fastapi",
            "database": "sqlite",
            "include_auth": False,
            "include_docker": False,
            "include_tests": False,
            "include_ci": False,
        }
        mapping = build_template_map(self._fastapi_manifest(), options)
        assert "app/db/session.py" in mapping.values()

    def test_auth_files_included_when_selected(self) -> None:
        options = {
            "framework": "fastapi",
            "database": "sqlite",
            "include_auth": True,
            "include_docker": False,
            "include_tests": False,
            "include_ci": False,
        }
        mapping = build_template_map(self._fastapi_manifest(), options)
        assert "app/core/security.py" in mapping.values()

    def test_docker_files_included_when_selected(self) -> None:
        options = {
            "framework": "fastapi",
            "database": "none",
            "include_auth": False,
            "include_docker": True,
            "include_tests": False,
            "include_ci": False,
        }
        mapping = build_template_map(self._fastapi_manifest(), options)
        assert "Dockerfile" in mapping.values()
        assert "docker-compose.yml" in mapping.values()

    def test_tests_included_when_selected(self) -> None:
        options = {
            "framework": "fastapi",
            "database": "none",
            "include_auth": False,
            "include_docker": False,
            "include_tests": True,
            "include_ci": False,
        }
        mapping = build_template_map(self._fastapi_manifest(), options)
        assert "tests/conftest.py" in mapping.values()


class TestGenerateProject:
    def _console(self) -> Console:
        return Console(quiet=True)

    def test_generates_fastapi_project(self, tmp_path: Path) -> None:
        options = {
            "project_name": "test-project",
            "framework": "fastapi",
            "database": "sqlite",
            "include_auth": False,
            "include_docker": False,
            "include_tests": True,
            "include_ci": False,
            "package_manager": "pip",
            "project_name_slug": "test_project",
        }
        result = generate_project("test-project", options, str(tmp_path), self._console())
        assert result is not None
        assert (tmp_path / "test-project" / "app" / "main.py").exists()
        assert (tmp_path / "test-project" / "pyproject.toml").exists()

    def test_returns_none_if_dir_exists(self, tmp_path: Path) -> None:
        (tmp_path / "test-project").mkdir()
        options = {
            "project_name": "test-project",
            "framework": "fastapi",
            "database": "none",
            "include_auth": False,
            "include_docker": False,
            "include_tests": False,
            "include_ci": False,
            "package_manager": "pip",
            "project_name_slug": "test_project",
        }
        result = generate_project("test-project", options, str(tmp_path), self._console())
        assert result is None

    def test_manifest_written(self, tmp_path: Path) -> None:
        options = {
            "project_name": "test-project",
            "framework": "fastapi",
            "database": "none",
            "include_auth": False,
            "include_docker": False,
            "include_tests": False,
            "include_ci": False,
            "package_manager": "pip",
            "project_name_slug": "test_project",
        }
        result = generate_project("test-project", options, str(tmp_path), self._console())
        assert result is not None
        manifest_path = result / MANIFEST_FILENAME
        assert manifest_path.exists()
        data = json.loads(manifest_path.read_text())
        assert data["template"] == "fastapi"

    def test_no_jinja2_markers_in_generated_files(self, tmp_path: Path) -> None:
        options = {
            "project_name": "test-project",
            "framework": "fastapi",
            "database": "sqlite",
            "include_auth": False,
            "include_docker": False,
            "include_tests": True,
            "include_ci": False,
            "package_manager": "pip",
            "project_name_slug": "test_project",
        }
        result = generate_project("test-project", options, str(tmp_path), self._console())
        assert result is not None
        for f in result.rglob("*"):
            if f.is_file() and f.suffix in (".py", ".toml", ".md", ".yml", ".yaml"):
                text = f.read_text(encoding="utf-8", errors="replace")
                assert "{{" not in text, f"Jinja2 marker '{{{{' found in {f}"
                assert "{%" not in text, f"Jinja2 marker '{{%' found in {f}"
