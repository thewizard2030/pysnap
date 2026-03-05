"""Tests for pysnap/registry.py"""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from pysnap.registry import search_registry


SAMPLE_ENTRIES = [
    {
        "name": "saas-starter",
        "description": "SaaS template with Stripe and multi-tenant",
        "framework": "fastapi",
        "url": "https://github.com/user/saas-starter",
        "stars": 200,
        "author": "user",
        "tags": ["saas", "stripe"],
    },
    {
        "name": "graphql-api",
        "description": "GraphQL API template with Strawberry",
        "framework": "fastapi",
        "url": "https://github.com/user/graphql",
        "stars": 50,
        "author": "user2",
        "tags": ["graphql", "strawberry"],
    },
    {
        "name": "django-blog",
        "description": "Classic blog with Django and Postgres",
        "framework": "django",
        "url": "https://github.com/user/django-blog",
        "stars": 100,
        "author": "user3",
        "tags": ["blog", "cms"],
    },
]


class TestSearchRegistry:
    def test_keyword_matches_name(self) -> None:
        results = search_registry(SAMPLE_ENTRIES, "saas")
        assert len(results) == 1
        assert results[0]["name"] == "saas-starter"

    def test_keyword_matches_description(self) -> None:
        results = search_registry(SAMPLE_ENTRIES, "GraphQL")
        assert len(results) >= 1

    def test_keyword_matches_tags(self) -> None:
        results = search_registry(SAMPLE_ENTRIES, "stripe")
        assert any(e["name"] == "saas-starter" for e in results)

    def test_framework_filter(self) -> None:
        results = search_registry(SAMPLE_ENTRIES, "api", framework="django")
        assert all(e["framework"] == "django" for e in results)

    def test_sorted_by_stars_descending(self) -> None:
        results = search_registry(SAMPLE_ENTRIES, "a")
        stars = [e["stars"] for e in results]
        assert stars == sorted(stars, reverse=True)

    def test_case_insensitive(self) -> None:
        results = search_registry(SAMPLE_ENTRIES, "BLOG")
        assert any(e["name"] == "django-blog" for e in results)

    def test_empty_when_no_match(self) -> None:
        results = search_registry(SAMPLE_ENTRIES, "xxxxnotfound")
        assert results == []


class TestFetchRegistry:
    def test_fetch_parses_json(self, tmp_path) -> None:
        """Mock the HTTP response to verify parsing."""
        from pysnap.registry import fetch_registry

        mock_data = json.dumps(SAMPLE_ENTRIES).encode()

        mock_resp = MagicMock()
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)
        mock_resp.read.return_value = mock_data

        with (
            patch("pysnap.registry.REGISTRY_CACHE_PATH", tmp_path / "registry.json"),
            patch("urllib.request.urlopen", return_value=mock_resp),
        ):
            entries = fetch_registry("https://example.com/registry.json")

        assert len(entries) == 3
        assert entries[0]["name"] == "saas-starter"
