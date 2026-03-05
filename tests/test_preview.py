"""Tests for pysnap/preview.py"""

from __future__ import annotations

from rich.tree import Tree

from pysnap.preview import build_preview_tree


class TestBuildPreviewTree:
    def _sample_template_map(self) -> dict[str, str]:
        return {
            "main.py.j2": "app/main.py",
            "pyproject.toml.j2": "pyproject.toml",
            "Dockerfile.j2": "Dockerfile",
            "tests/conftest.py.j2": "tests/conftest.py",
        }

    def _options(self, **overrides) -> dict:
        base = {
            "project_name": "my-project",
            "framework": "fastapi",
            "database": "none",
            "include_auth": False,
            "include_docker": True,
            "include_tests": True,
        }
        base.update(overrides)
        return base

    def test_returns_rich_tree(self) -> None:
        tree = build_preview_tree(self._sample_template_map(), self._options())
        assert isinstance(tree, Tree)

    def test_tree_label_contains_project_name(self) -> None:
        tree = build_preview_tree(self._sample_template_map(), self._options())
        assert "my-project" in str(tree.label)

    def test_docker_file_annotated(self) -> None:
        """Files known to belong to the Docker group should be annotated."""
        tmap = {"Dockerfile.j2": "Dockerfile"}
        tree = build_preview_tree(tmap, self._options(include_docker=True))
        # Convert tree to text via Rich console
        from rich.console import Console
        from io import StringIO
        buf = StringIO()
        c = Console(file=buf, width=120)
        c.print(tree)
        text = buf.getvalue()
        assert "Docker" in text

    def test_correct_file_count(self) -> None:
        """The tree should include all files from the template map."""
        tmap = self._sample_template_map()
        tree = build_preview_tree(tmap, self._options())
        from rich.console import Console
        from io import StringIO
        buf = StringIO()
        c = Console(file=buf, width=120)
        c.print(tree)
        text = buf.getvalue()
        # All output file names should appear somewhere in the tree text
        for out_path in tmap.values():
            filename = out_path.split("/")[-1]
            assert filename in text, f"{filename} not found in tree output"
