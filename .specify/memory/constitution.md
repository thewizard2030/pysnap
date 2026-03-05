<!--
Sync Impact Report
===================
- Version change: N/A (initial) -> 1.0.0
- Modified principles: N/A (first constitution)
- Added sections:
  - Core Principles (6 principles: Developer Experience, Correctness,
    Backward Compatibility, Extensibility, Minimal Magic,
    Testing as a First-Class Citizen)
  - Technical Constraints
  - Development Workflow
  - Governance
- Removed sections: None
- Templates requiring updates:
  - .specify/templates/plan-template.md ✅ reviewed (Constitution Check
    section aligns with new principles; no changes needed)
  - .specify/templates/spec-template.md ✅ reviewed (scope/requirements
    structure compatible; no changes needed)
  - .specify/templates/tasks-template.md ✅ reviewed (task categorization
    compatible; testing tasks align with Principle VI)
- Follow-up TODOs: None
-->

# Pysnap Constitution

## Core Principles

### I. Developer Experience

Every interaction with pysnap MUST feel polished, fast, and intuitive.
This is the highest-priority principle; all other principles are
subordinate when trade-offs arise.

- CLI output MUST use clear formatting (colors, spinners, structured
  messages via Rich) so the developer always knows what is happening.
- Interactive prompts MUST have sensible defaults. A developer MUST be
  able to scaffold a working project by pressing Enter through every
  prompt.
- Error messages MUST be actionable: state what went wrong, why, and
  what the developer can do to fix it.
- Project generation MUST complete in under 5 seconds on commodity
  hardware.
- The `--help` output for every command MUST be self-documenting and
  sufficient to use the tool without reading external docs.

### II. Correctness

Generated project code MUST always be runnable on first try with zero
manual edits.

- Every generated project MUST pass `pip install -e .` (or the
  equivalent for the chosen package manager) without errors.
- Every generated project MUST start its development server
  successfully on the first run.
- Every generated project's test suite MUST pass on first run with
  zero failures.
- Template variables MUST never leak into generated output. All
  placeholders MUST be resolved before files are written.
- CI/CD workflows included in generated projects MUST be valid and
  functional against their target platforms (GitHub Actions, etc.).

### III. Backward Compatibility

Existing pysnap commands MUST never break between versions.

- Public CLI commands (e.g., `pysnap create`) MUST NOT change their
  argument signatures or default behavior in minor or patch releases.
- Removal or renaming of a command MUST only occur in a major version
  bump and MUST be preceded by at least one release with a deprecation
  warning.
- Configuration file formats MUST remain backward-compatible within a
  major version series.
- The pysnap public Python API (if any) follows semantic versioning:
  breaking changes require a major version bump.

### IV. Extensibility

Every feature MUST be designed so community contributors can add new
framework templates without touching core logic.

- Framework scaffolding MUST be implemented through a template registry
  pattern. Adding a new framework (e.g., Litestar, Starlette) MUST NOT
  require modifications to the CLI command layer or the generation
  engine.
- Templates MUST be self-contained directories that declare their own
  metadata (name, description, prompts, default values) via a manifest
  file.
- A `pysnap use <template-url>` command MUST support community
  templates hosted externally (Git repos, tarballs).
- Hook points (pre-generation, post-generation) MUST be available for
  templates to run custom setup logic.

### V. Minimal Magic

Generated projects MUST be readable and educational. Developers MUST
learn from the output rather than being confused by it.

- Generated code MUST NOT use metaprogramming, dynamic imports, or
  code generation at runtime unless the target framework requires it.
- Every generated file MUST contain a clear purpose visible from its
  name and a brief docstring or header comment.
- Directory structures MUST follow the conventions of the target
  framework's official documentation.
- Dependencies in generated `pyproject.toml` MUST be pinned to
  compatible ranges (e.g., `>=X.Y,<X+1`) with no unnecessary
  transitive dependencies.
- Generated code SHOULD prefer explicit imports, explicit
  configuration, and standard-library solutions over third-party
  abstractions.

### VI. Testing as a First-Class Citizen

Every generated project includes a working test suite by default, and
pysnap itself MUST have full test coverage.

- Every generated project MUST include a `tests/` directory with at
  least one passing test (e.g., a health-check endpoint test).
- Generated test suites MUST include a `conftest.py` with reusable
  fixtures (app client, database session, etc.) appropriate to the
  chosen framework.
- Pysnap's own codebase MUST maintain >= 90% line coverage as measured
  by `pytest --cov`.
- Every new pysnap feature MUST ship with unit tests covering its
  happy path and at least one error/edge case.
- Integration tests MUST verify that generated projects pass their own
  test suites end-to-end (generate -> install -> test).

## Technical Constraints

- **Language/Version**: Python >= 3.9 (as declared in `pyproject.toml`).
- **CLI Framework**: Typer (with Rich for output formatting).
- **Templating Engine**: Jinja2 for all code generation.
- **Interactive Prompts**: Questionary for user input during scaffolding.
- **Build System**: Hatchling.
- **Linting/Formatting**: Ruff.
- **License**: MIT.
- **Supported Frameworks**: FastAPI (stable), Django (planned),
  Flask (planned), community templates via registry.

## Development Workflow

- All changes MUST pass `ruff check` and `ruff format --check` before
  merge.
- All changes MUST pass the full `pytest` suite.
- New features MUST include tests that cover both pysnap internals and
  the correctness of generated output.
- Pull requests MUST reference the relevant principle(s) from this
  constitution when introducing architectural decisions.
- Deprecations MUST follow the process defined in Principle III:
  deprecation warning in release N, removal no earlier than release
  N+1 (major).

## Governance

- This constitution is the authoritative source of design and
  development policy for pysnap. It supersedes informal conventions,
  ad-hoc decisions, and any conflicting documentation.
- Amendments to this constitution require:
  1. A written proposal describing the change and its rationale.
  2. Review and approval by at least one project maintainer.
  3. A version bump to this document following semantic versioning
     (MAJOR for principle removals/redefinitions, MINOR for new
     principles or material expansions, PATCH for clarifications).
  4. A migration plan if the amendment affects existing templates,
     commands, or contributor workflows.
- All pull requests and code reviews MUST verify compliance with the
  principles defined above. Non-compliance MUST be justified in
  writing with a reference to the specific trade-off.

**Version**: 1.0.0 | **Ratified**: 2026-03-04 | **Last Amended**: 2026-03-04
