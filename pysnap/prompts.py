"""
Interactive prompt logic for pysnap.

Accepts a partial options dict (pre-filled from CLI flags) and only prompts
for keys whose value is None.  Plugin-provided choices are merged into the
framework and database selection lists.
"""

from __future__ import annotations

from typing import Any

import questionary

from pysnap.config import (
    DEFAULT_OPTIONS,
    SUPPORTED_DATABASES,
    SUPPORTED_FRAMEWORKS,
    SUPPORTED_PACKAGE_MANAGERS,
)

# ---------------------------------------------------------------------------
# Custom questionary theme matching pysnap branding
# ---------------------------------------------------------------------------

pysnap_style = questionary.Style(
    [
        ("qmark", "fg:#ff6b6b bold"),
        ("question", "bold"),
        ("answer", "fg:#6bffd4 bold"),
        ("pointer", "fg:#ff6b6b bold"),
        ("highlighted", "fg:#6bffd4 bold"),
        ("selected", "fg:#6bffd4"),
        ("separator", "fg:#6c5ce7"),
        ("instruction", "fg:#aaaaaa"),
        ("text", ""),
        ("disabled", "fg:#858585 italic"),
    ]
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def ask_project_options(partial: dict[str, Any | None]) -> dict[str, Any] | None:
    """Prompt for any options that are None in *partial*.

    Parameters
    ----------
    partial:
        A dict with the same keys as DEFAULT_OPTIONS.  Keys with a non-None
        value will skip their corresponding prompt.

    Returns
    -------
    dict
        Completed options dict, or None if the user cancelled.
    """
    try:
        return _collect(partial)
    except KeyboardInterrupt:
        return None


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _collect(partial: dict[str, Any | None]) -> dict[str, Any] | None:
    """Run only the prompts for options that are still None."""
    options: dict[str, Any] = dict(partial)

    # Merge plugin-provided choices (no-op if no plugins installed)
    framework_choices = _framework_choices()
    database_choices = _database_choices()

    # --- Framework ---
    if options.get("framework") is None:
        answer = questionary.select(
            "Which framework?",
            choices=framework_choices,
            default=_choice_by_value(framework_choices, DEFAULT_OPTIONS["framework"]),
            style=pysnap_style,
        ).ask()
        if answer is None:
            return None
        options["framework"] = answer

    # --- Database ---
    if options.get("database") is None:
        answer = questionary.select(
            "Which database?",
            choices=database_choices,
            default=_choice_by_value(database_choices, DEFAULT_OPTIONS["database"]),
            style=pysnap_style,
        ).ask()
        if answer is None:
            return None
        options["database"] = answer

    # --- Auth ---
    if options.get("include_auth") is None:
        answer = questionary.confirm(
            "Include JWT authentication?",
            default=DEFAULT_OPTIONS["include_auth"],
            style=pysnap_style,
        ).ask()
        if answer is None:
            return None
        options["include_auth"] = answer

    # --- Docker ---
    if options.get("include_docker") is None:
        answer = questionary.confirm(
            "Include Docker (Dockerfile + docker-compose)?",
            default=DEFAULT_OPTIONS["include_docker"],
            style=pysnap_style,
        ).ask()
        if answer is None:
            return None
        options["include_docker"] = answer

    # --- CI ---
    if options.get("include_ci") is None:
        answer = questionary.confirm(
            "Include GitHub Actions CI?",
            default=DEFAULT_OPTIONS["include_ci"],
            style=pysnap_style,
        ).ask()
        if answer is None:
            return None
        options["include_ci"] = answer

    # --- Package manager ---
    if options.get("package_manager") is None:
        pm_choices = [
            questionary.Choice("uv  (recommended)", value="uv"),
            questionary.Choice("pip", value="pip"),
            questionary.Choice("poetry", value="poetry"),
        ]
        answer = questionary.select(
            "Which package manager?",
            choices=pm_choices,
            default=pm_choices[0],
            style=pysnap_style,
        ).ask()
        if answer is None:
            return None
        options["package_manager"] = answer

    # --- Tests ---
    if options.get("include_tests") is None:
        answer = questionary.confirm(
            "Include pytest test suite?",
            default=DEFAULT_OPTIONS["include_tests"],
            style=pysnap_style,
        ).ask()
        if answer is None:
            return None
        options["include_tests"] = answer

    return options


def _framework_choices() -> list[questionary.Choice]:
    choices = [
        questionary.Choice(f"{display}  (built-in)", value=key)
        for key, display in SUPPORTED_FRAMEWORKS.items()
    ]
    # Merge plugin-provided framework choices
    try:
        from pysnap.plugins import discover_plugins

        for plugin in discover_plugins():
            if plugin.get("type") == "framework":
                choices.append(
                    questionary.Choice(
                        f"{plugin['display_name']}  (plugin)",
                        value=plugin["name"],
                    )
                )
    except Exception:  # noqa: BLE001
        pass
    return choices


def _database_choices() -> list[questionary.Choice]:
    choices = [
        questionary.Choice(display, value=key)
        for key, display in SUPPORTED_DATABASES.items()
    ]
    # Merge plugin-provided database choices
    try:
        from pysnap.plugins import discover_plugins

        for plugin in discover_plugins():
            if plugin.get("type") == "database":
                choices.append(
                    questionary.Choice(
                        f"{plugin['display_name']}  (plugin)",
                        value=plugin["name"],
                    )
                )
    except Exception:  # noqa: BLE001
        pass
    return choices


def _choice_by_value(choices: list[questionary.Choice], value: str) -> questionary.Choice:
    """Return the Choice whose value matches *value*, or the first choice."""
    for c in choices:
        if c.value == value:
            return c
    return choices[0]
