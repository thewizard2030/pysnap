"""
Community template registry client.

Fetches the curated template list from the pysnap GitHub repository and
supports filtering by keyword and framework.  Results are cached locally
for REGISTRY_CACHE_TTL_SECONDS seconds.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from pysnap.config import REGISTRY_CACHE_PATH, REGISTRY_CACHE_TTL_SECONDS, REGISTRY_URL


def fetch_registry(url: str = REGISTRY_URL) -> list[dict[str, Any]]:
    """Fetch the community registry, using a local cache when fresh.

    Parameters
    ----------
    url:
        Override the registry URL (used in tests to inject mock data).

    Returns
    -------
    list of RegistryEntry dicts.

    Raises
    ------
    OSError / urllib.error.URLError
        When the registry cannot be reached and there is no cached copy.
    """
    # Try cache first
    cached = _load_cache()
    if cached is not None:
        return cached

    # Fetch from network
    entries = _download(url)
    _save_cache(entries)
    return entries


def search_registry(
    entries: list[dict[str, Any]],
    keyword: str,
    *,
    framework: str | None = None,
) -> list[dict[str, Any]]:
    """Filter registry entries by *keyword* and optional *framework*.

    Parameters
    ----------
    entries:
        Full list of RegistryEntry dicts.
    keyword:
        Case-insensitive search term matched against name, description, tags.
    framework:
        Optional framework filter (exact match on the ``framework`` field).

    Returns
    -------
    Filtered list, sorted by stars descending.
    """
    kw = keyword.lower()
    results: list[dict[str, Any]] = []

    for entry in entries:
        # Framework filter
        if framework and entry.get("framework", "").lower() != framework.lower():
            continue

        # Keyword match
        searchable = " ".join([
            entry.get("name", ""),
            entry.get("description", ""),
            " ".join(entry.get("tags", [])),
        ]).lower()

        if kw in searchable:
            results.append(entry)

    # Sort by stars descending
    results.sort(key=lambda e: e.get("stars", 0), reverse=True)
    return results


# ---------------------------------------------------------------------------
# Cache helpers
# ---------------------------------------------------------------------------


def _load_cache() -> list[dict] | None:
    if not REGISTRY_CACHE_PATH.exists():
        return None
    try:
        data = json.loads(REGISTRY_CACHE_PATH.read_text(encoding="utf-8"))
        fetched_at = data.get("_fetched_at", 0)
        if time.time() - fetched_at < REGISTRY_CACHE_TTL_SECONDS:
            return data.get("entries", [])
    except Exception:  # noqa: BLE001
        pass
    return None


def _save_cache(entries: list[dict]) -> None:
    REGISTRY_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {"_fetched_at": time.time(), "entries": entries}
    REGISTRY_CACHE_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _download(url: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "pysnap-cli"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise OSError(f"Cannot reach registry at {url}: {exc}") from exc
