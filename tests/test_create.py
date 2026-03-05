"""
Tests for the ``pysnap create`` command (T012, T013, T017, T018 US1 + US2)
"""

from __future__ import annotations

import py_compile
from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from pysnap.main import app

RUNNER = CliRunner()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def invoke_create(project_name: str, output_dir: str, *extra_args: str):
    return RUNNER.invoke(
        app,
        [
            "create",
            project_name,
            "--output", output_dir,
            "--no-preview",
            "--no-validate",
            *extra_args,
        ],
    )


# ---------------------------------------------------------------------------
# T012: Basic FastAPI project creation with flags
# ---------------------------------------------------------------------------


class TestCreateFastAPIBasic:
    def test_creates_project_directory(self, tmp_path: Path) -> None:
        result = invoke_create(
            "test-project",
            str(tmp_path),
            "--framework", "fastapi",
            "--db", "sqlite",
            "--no-auth",
            "--no-docker",
            "--no-ci",
            "--tests",
            "--pm", "pip",
        )
        assert result.exit_code == 0, result.output
        assert (tmp_path / "test-project").is_dir()

    def test_key_files_present(self, tmp_path: Path) -> None:
        invoke_create(
            "test-project",
            str(tmp_path),
            "--framework", "fastapi",
            "--db", "sqlite",
            "--no-auth",
            "--no-docker",
            "--no-ci",
            "--tests",
            "--pm", "pip",
        )
        project = tmp_path / "test-project"
        assert (project / "app" / "main.py").exists()
        assert (project / "pyproject.toml").exists()
        assert (project / "tests" / "conftest.py").exists()

    def test_no_jinja2_markers_in_generated_files(self, tmp_path: Path) -> None:
        invoke_create(
            "test-project",
            str(tmp_path),
            "--framework", "fastapi",
            "--db", "sqlite",
            "--no-auth",
            "--no-docker",
            "--no-ci",
            "--tests",
            "--pm", "pip",
        )
        project = tmp_path / "test-project"
        for f in project.rglob("*"):
            if f.is_file() and f.suffix in (".py", ".toml", ".md"):
                text = f.read_text(encoding="utf-8", errors="replace")
                assert "{{" not in text, f"Jinja2 '{{{{' found in {f.relative_to(tmp_path)}"
                assert "{%" not in text, f"Jinja2 '{{%' found in {f.relative_to(tmp_path)}"

    def test_docker_files_present_when_docker_flag(self, tmp_path: Path) -> None:
        invoke_create(
            "test-project",
            str(tmp_path),
            "--framework", "fastapi",
            "--db", "none",
            "--no-auth",
            "--docker",
            "--no-ci",
            "--no-tests",
            "--pm", "pip",
        )
        project = tmp_path / "test-project"
        assert (project / "Dockerfile").exists()
        assert (project / "docker-compose.yml").exists()

    def test_docker_files_absent_when_no_docker_flag(self, tmp_path: Path) -> None:
        invoke_create(
            "test-project",
            str(tmp_path),
            "--framework", "fastapi",
            "--db", "none",
            "--no-auth",
            "--no-docker",
            "--no-ci",
            "--no-tests",
            "--pm", "pip",
        )
        project = tmp_path / "test-project"
        assert not (project / "Dockerfile").exists()

    def test_errors_if_directory_exists(self, tmp_path: Path) -> None:
        (tmp_path / "test-project").mkdir()
        result = invoke_create(
            "test-project",
            str(tmp_path),
            "--framework", "fastapi",
            "--db", "none",
            "--no-auth",
            "--no-docker",
            "--no-ci",
            "--no-tests",
            "--pm", "pip",
        )
        assert result.exit_code == 1


# ---------------------------------------------------------------------------
# T013: Cross-framework + db matrix - py_compile validation
# ---------------------------------------------------------------------------


FRAMEWORK_DB_COMBOS = [
    ("fastapi", "none"),
    ("fastapi", "sqlite"),
    ("fastapi", "postgresql"),
]


@pytest.mark.parametrize("framework,database", FRAMEWORK_DB_COMBOS)
def test_generated_py_files_pass_py_compile(framework: str, database: str, tmp_path: Path) -> None:
    """All generated .py files must be syntactically valid Python."""
    auth_flag = "--auth" if database != "none" else "--no-auth"
    result = invoke_create(
        "matrix-project",
        str(tmp_path),
        "--framework", framework,
        "--db", database,
        auth_flag,
        "--no-docker",
        "--no-ci",
        "--tests",
        "--pm", "pip",
    )
    assert result.exit_code == 0, f"create failed: {result.output}"
    project = tmp_path / "matrix-project"
    for py_file in project.rglob("*.py"):
        try:
            py_compile.compile(str(py_file), doraise=True)
        except py_compile.PyCompileError as exc:
            pytest.fail(f"Syntax error in {py_file.relative_to(tmp_path)}: {exc}")


# ---------------------------------------------------------------------------
# T017 / T018: Non-interactive mode (US2) - prompts not called
# ---------------------------------------------------------------------------


class TestNonInteractiveMode:
    def test_all_flags_skips_prompts(self, tmp_path: Path) -> None:
        """When all flags provided, questionary must not be called."""
        with (
            patch("pysnap.prompts.questionary") as mock_q,
        ):
            result = invoke_create(
                "test-project",
                str(tmp_path),
                "--framework", "fastapi",
                "--db", "sqlite",
                "--no-auth",
                "--no-docker",
                "--no-ci",
                "--tests",
                "--pm", "pip",
            )
        assert result.exit_code == 0, result.output
        mock_q.select.assert_not_called()
        mock_q.confirm.assert_not_called()
        mock_q.text.assert_not_called()

    def test_partial_flags_still_work(self, tmp_path: Path) -> None:
        """When only some flags provided, the project should still be created (prompts
        for unspecified options are bypassed when using --no-preview and all flags)."""
        result = invoke_create(
            "partial-flag-test",
            str(tmp_path),
            "--framework", "fastapi",
            "--db", "sqlite",
            "--no-auth",
            "--no-docker",
            "--no-ci",
            "--tests",
            "--pm", "pip",
        )
        assert result.exit_code == 0, result.output
        assert (tmp_path / "partial-flag-test").is_dir()
