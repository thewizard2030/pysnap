"""
Tests for pysnap/manifest.py
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from pysnap.config import MANIFEST_FILENAME, MANIFEST_SCHEMA_VERSION, PYSNAP_VERSION
from pysnap.manifest import read_manifest, write_manifest


class TestWriteManifest:
    def test_creates_file(self, tmp_path: Path) -> None:
        write_manifest(
            project_path=tmp_path,
            template="fastapi",
            template_version="1.0.0",
            options={"framework": "fastapi", "database": "sqlite"},
            infrastructure_files=["Dockerfile", "docker-compose.yml"],
        )
        assert (tmp_path / MANIFEST_FILENAME).exists()

    def test_schema_fields_present(self, tmp_path: Path) -> None:
        write_manifest(
            project_path=tmp_path,
            template="fastapi",
            template_version="1.0.0",
            options={"framework": "fastapi", "database": "sqlite"},
            infrastructure_files=[],
        )
        data = json.loads((tmp_path / MANIFEST_FILENAME).read_text())
        assert data["schema_version"] == MANIFEST_SCHEMA_VERSION
        assert data["pysnap_version"] == PYSNAP_VERSION
        assert data["template"] == "fastapi"
        assert data["template_version"] == "1.0.0"
        assert "options" in data
        assert "infrastructure_files" in data
        assert "generated_at" in data

    def test_generated_at_is_iso_utc(self, tmp_path: Path) -> None:
        write_manifest(
            project_path=tmp_path,
            template="fastapi",
            template_version="1.0.0",
            options={},
            infrastructure_files=[],
        )
        data = json.loads((tmp_path / MANIFEST_FILENAME).read_text())
        # Should parse as a valid ISO timestamp
        dt = datetime.fromisoformat(data["generated_at"])
        assert dt.tzinfo is not None  # Must be timezone-aware

    def test_infrastructure_files_sorted(self, tmp_path: Path) -> None:
        write_manifest(
            project_path=tmp_path,
            template="fastapi",
            template_version="1.0.0",
            options={},
            infrastructure_files=["docker-compose.yml", ".github/workflows/ci.yml", "Dockerfile"],
        )
        data = json.loads((tmp_path / MANIFEST_FILENAME).read_text())
        assert data["infrastructure_files"] == sorted(
            [".github/workflows/ci.yml", "Dockerfile", "docker-compose.yml"]
        )

    def test_slug_field_excluded_from_options(self, tmp_path: Path) -> None:
        write_manifest(
            project_path=tmp_path,
            template="fastapi",
            template_version="1.0.0",
            options={"project_name": "my-app", "project_name_slug": "my_app"},
            infrastructure_files=[],
        )
        data = json.loads((tmp_path / MANIFEST_FILENAME).read_text())
        assert "project_name_slug" not in data["options"]
        assert "project_name" in data["options"]


class TestReadManifest:
    def test_roundtrip(self, tmp_path: Path) -> None:
        opts = {"framework": "fastapi", "database": "sqlite", "include_auth": True}
        write_manifest(
            project_path=tmp_path,
            template="fastapi",
            template_version="1.0.0",
            options=opts,
            infrastructure_files=["Dockerfile"],
        )
        data = read_manifest(tmp_path)
        assert data["template"] == "fastapi"
        assert data["options"]["framework"] == "fastapi"

    def test_raises_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError, match=MANIFEST_FILENAME):
            read_manifest(tmp_path)

    def test_raises_value_error_on_corrupt_json(self, tmp_path: Path) -> None:
        (tmp_path / MANIFEST_FILENAME).write_text("not json", encoding="utf-8")
        with pytest.raises(ValueError, match="Corrupt"):
            read_manifest(tmp_path)
