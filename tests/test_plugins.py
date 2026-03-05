"""Tests for pysnap/plugins.py"""

from __future__ import annotations

import warnings
from unittest.mock import MagicMock, patch

from pysnap.plugins import discover_plugins


class TestDiscoverPlugins:
    def _make_ep(self, name: str, registration: dict | list) -> MagicMock:
        ep = MagicMock()
        ep.name = name
        ep.load.return_value = lambda: (
            registration if isinstance(registration, list) else [registration]
        )
        return ep

    def _valid_plugin(self, name: str = "my-framework", ptype: str = "framework") -> dict:
        return {
            "type": ptype,
            "name": name,
            "display_name": "My Framework",
            "template_path": "/tmp/templates/my-framework",
            "description": "A test plugin",
        }

    def test_returns_empty_when_no_plugins(self) -> None:
        with patch("importlib.metadata.entry_points", return_value=[]):
            result = discover_plugins()
        assert result == []

    def test_returns_valid_plugin(self) -> None:
        ep = self._make_ep("my-framework", self._valid_plugin())
        with patch("importlib.metadata.entry_points", return_value=[ep]):
            result = discover_plugins()
        assert len(result) == 1
        assert result[0]["name"] == "my-framework"

    def test_rejects_plugin_conflicting_with_builtin_framework(self) -> None:
        ep = self._make_ep("conflict", self._valid_plugin(name="fastapi"))
        with patch("importlib.metadata.entry_points", return_value=[ep]):
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                result = discover_plugins()
        assert result == []
        assert any("fastapi" in str(warning.message) for warning in w)

    def test_rejects_plugin_with_missing_required_keys(self) -> None:
        bad_reg = {"type": "framework", "name": "incomplete"}  # missing display_name, template_path
        ep = self._make_ep("incomplete", bad_reg)
        with patch("importlib.metadata.entry_points", return_value=[ep]):
            with warnings.catch_warnings(record=True):
                warnings.simplefilter("always")
                result = discover_plugins()
        assert result == []

    def test_plugin_appears_in_results(self) -> None:
        ep = self._make_ep("db-plugin", self._valid_plugin(name="cassandra", ptype="database"))
        with patch("importlib.metadata.entry_points", return_value=[ep]):
            result = discover_plugins()
        assert any(p["name"] == "cassandra" for p in result)
