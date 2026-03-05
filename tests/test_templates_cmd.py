"""Tests for pysnap/commands/templates_cmd.py"""

from __future__ import annotations

from typer.testing import CliRunner

from pysnap.main import app

RUNNER = CliRunner()


class TestTemplatesList:
    def test_list_output_contains_fastapi(self) -> None:
        result = RUNNER.invoke(app, ["templates", "list"])
        assert result.exit_code == 0, result.output
        assert "fastapi" in result.output.lower()

    def test_list_output_contains_built_in_label(self) -> None:
        result = RUNNER.invoke(app, ["templates", "list"])
        assert "Built-in" in result.output


class TestTemplatesSearch:
    def test_search_errors_gracefully_on_network_failure(self) -> None:
        from unittest.mock import patch
        with patch("pysnap.registry.fetch_registry", side_effect=OSError("no network")):
            result = RUNNER.invoke(app, ["templates", "search", "fastapi"])
        assert result.exit_code == 1
        assert "Error" in result.output
