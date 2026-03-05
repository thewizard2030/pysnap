"""Tests for pysnap/validator.py"""

from __future__ import annotations

from pathlib import Path

from pysnap.validator import validate_syntax


class TestValidateSyntax:
    def test_passes_for_valid_python(self, tmp_path: Path) -> None:
        (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
        failures = validate_syntax(tmp_path)
        assert failures == []

    def test_fails_for_syntax_error(self, tmp_path: Path) -> None:
        (tmp_path / "bad.py").write_text("def broken(\n", encoding="utf-8")
        failures = validate_syntax(tmp_path)
        assert len(failures) == 1
        assert "bad.py" in failures[0][0]

    def test_returns_empty_for_no_py_files(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Hi", encoding="utf-8")
        assert validate_syntax(tmp_path) == []

    def test_identifies_multiple_failures(self, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_text("def broken(\n", encoding="utf-8")
        (tmp_path / "b.py").write_text("another syntax error (", encoding="utf-8")
        failures = validate_syntax(tmp_path)
        assert len(failures) == 2
