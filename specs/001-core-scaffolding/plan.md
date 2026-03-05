# Implementation Plan: Pysnap v1.0 Core Scaffolding

**Branch**: `001-core-scaffolding` | **Date**: 2026-03-04 | **Spec**: [spec.md](file:///e:/open%20source%20projects/pysnap/specs/001-core-scaffolding/spec.md)
**Input**: Feature specification from `/specs/001-core-scaffolding/spec.md`

## Summary

Build pysnap v1.0, a Python CLI tool that scaffolds production-ready
FastAPI, Django, and Flask projects interactively, with community
template support, plugin extensibility, project updates, and post-
generation validation. The existing codebase provides a working FastAPI
scaffold flow (Typer CLI, Questionary prompts, Jinja2 generation) that
must be refactored into a modular architecture and extended with 9 new
capabilities.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Typer >= 0.12, Rich >= 13.0, Questionary >= 2.0, Jinja2 >= 3.1
**Storage**: Filesystem (generated projects + `.pysnap.json` manifest); community registry via HTTPS JSON
**Testing**: pytest with `tmp_path` fixtures, `py_compile` for generated file validation
**Target Platform**: Cross-platform CLI (Windows, macOS, Linux)
**Project Type**: CLI tool (PyPI package)
**Performance Goals**: Project generation in < 5 seconds on commodity hardware
**Constraints**: Zero runtime dependencies beyond declared set; generated projects must run on first try
**Scale/Scope**: 3 built-in framework templates, ~30 template files per framework, community registry

## Constitution Check

_GATE: Must pass before Phase 0 research. Re-check after Phase 1 design._

| Principle                          | Status | Notes                                                                                                         |
| ---------------------------------- | ------ | ------------------------------------------------------------------------------------------------------------- |
| I. Developer Experience            | PASS   | Rich output, Questionary prompts with defaults, actionable errors, < 5s generation, self-documenting `--help` |
| II. Correctness                    | PASS   | Post-generation validation (py_compile + pytest), template tests with `tmp_path`, CI workflows validated      |
| III. Backward Compatibility        | PASS   | Existing `pysnap create` signature preserved. New commands are additive. Version bumped to 1.0.0              |
| IV. Extensibility                  | PASS   | Template registry pattern with manifest files, plugin entry points, community `pysnap use` command            |
| V. Minimal Magic                   | PASS   | Jinja2 templates with `.j2` extension, explicit imports in generated code, framework-conventional structures  |
| VI. Testing as First-Class Citizen | PASS   | Generated projects include `tests/` with conftest + health test. pysnap itself tested via pytest + tmp_path   |

## Project Structure

### Documentation (this feature)

```text
specs/001-core-scaffolding/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (CLI contracts)
└── tasks.md             # Phase 2 output (/speckit.tasks)
```

### Source Code (repository root)

```text
pysnap/
├── __init__.py              # Package version
├── main.py                  # Typer app, command definitions
├── commands/                # Command implementations [NEW]
│   ├── __init__.py
│   ├── create.py            # Interactive + flag-based scaffolding
│   ├── add.py               # Add boilerplate to existing project
│   ├── update.py            # Update infrastructure files
│   └── templates_cmd.py     # list + search subcommands
├── prompts.py               # Questionary prompt logic (refactored)
├── generator.py             # Jinja2 rendering engine (refactored)
├── preview.py               # Tree preview before generation [NEW]
├── validator.py             # Post-generation validation [NEW]
├── plugins.py               # Plugin discovery via entry points [NEW]
├── registry.py              # Community template registry client [NEW]
├── manifest.py              # .pysnap.json read/write [NEW]
├── community.py             # Clone + validate community templates [NEW]
├── config.py                # Internal pysnap config constants [NEW]
├── templates/
│   ├── fastapi/             # Existing FastAPI templates
│   │   ├── template.json    # Template manifest [NEW]
│   │   └── *.j2             # Existing template files
│   ├── django/              # Django templates [NEW]
│   │   ├── template.json
│   │   └── *.j2
│   └── flask/               # Flask templates [NEW]
│       ├── template.json
│       └── *.j2
└── _shared/                 # Shared template fragments [NEW]
    ├── gitignore.j2
    ├── env_example.j2
    ├── Dockerfile.j2
    ├── docker-compose.yml.j2
    └── ci.yml.j2

tests/                       # pysnap's own test suite [NEW]
├── conftest.py              # Shared fixtures (tmp_path helpers)
├── test_create.py           # Create command (interactive + flags)
├── test_generator.py        # Jinja2 rendering engine
├── test_prompts.py          # Prompt logic
├── test_preview.py          # Tree preview
├── test_validator.py        # Post-generation validation
├── test_plugins.py          # Plugin discovery
├── test_registry.py         # Registry client
├── test_manifest.py         # .pysnap.json handling
├── test_community.py        # Community template cloning
├── test_add.py              # Add command
├── test_update.py           # Update command
└── test_templates_cmd.py    # Templates list/search commands
```

**Structure Decision**: Single-project layout at repository root. The
`pysnap/` directory is the installable package. Templates are bundled
inside the package via `PackageLoader`. A new `commands/` subpackage
separates command implementations from the Typer entry point. A `tests/`
directory at the repo root contains pysnap's own test suite.

## Complexity Tracking

> No Constitution Check violations to justify.

---

## Proposed Changes

### Component 1: CLI Layer Refactor

Split `main.py` into a thin command router and separate command modules
under `pysnap/commands/`. This enables each command (`create`, `add`,
`update`, `templates`) to be developed and tested independently.

#### [MODIFY] [main.py](file:///e:/open%20source%20projects/pysnap/pysnap/main.py)

Reduce to Typer app definition and command registration. Remove inline
`create` logic. Add CLI flags to `create` for non-interactive mode
(`--framework`, `--db`, `--auth`, `--docker`, `--ci`, `--tests`,
`--pm`). Register `add`, `update`, and `templates` command groups.

#### [NEW] [commands/create.py](file:///e:/open%20source%20projects/pysnap/pysnap/commands/create.py)

Extract create logic from `main.py`. Accept all options as both flags
and interactive prompts. If a flag is provided, skip its prompt. If all
flags are provided or no TTY is attached, skip all prompts.

#### [NEW] [commands/add.py](file:///e:/open%20source%20projects/pysnap/pysnap/commands/add.py)

Implement `pysnap add <component>` (docker, ci, auth, tests). Detect
existing project, render only the requested component's templates, warn
before overwriting.

#### [NEW] [commands/update.py](file:///e:/open%20source%20projects/pysnap/pysnap/commands/update.py)

Implement `pysnap update`. Read `.pysnap.json` manifest, re-render
infrastructure files from current template version, show diff before
writing, preserve application code.

#### [NEW] [commands/templates_cmd.py](file:///e:/open%20source%20projects/pysnap/pysnap/commands/templates_cmd.py)

Implement `pysnap templates list` (formatted table of built-in +
plugin templates) and `pysnap templates search <keyword>` (query
community registry).

---

### Component 2: Prompt System

#### [MODIFY] [prompts.py](file:///e:/open%20source%20projects/pysnap/pysnap/prompts.py)

Refactor to accept partial options dict (from CLI flags) and only prompt
for missing values. Add plugin-provided choices to the framework and
database prompts. Return the complete options dict.

---

### Component 3: Generation Engine

#### [MODIFY] [generator.py](file:///e:/open%20source%20projects/pysnap/pysnap/generator.py)

Refactor `_get_template_map` to read from `template.json` manifest
instead of hardcoding file paths. Support framework-agnostic rendering
by loading templates from the correct framework subdirectory. After
rendering, write `.pysnap.json` manifest to the generated project root.
Add Ctrl+C cleanup handler to remove partially written files.

#### [NEW] [manifest.py](file:///e:/open%20source%20projects/pysnap/pysnap/manifest.py)

Read/write `.pysnap.json` files. Schema: `{ "template": "<name>",
"version": "<version>", "options": { ... }, "infrastructure_files":
["Dockerfile", "docker-compose.yml", ...], "generated_at": "<ISO
timestamp>" }`.

---

### Component 4: Preview System

#### [NEW] [preview.py](file:///e:/open%20source%20projects/pysnap/pysnap/preview.py)

Build a Rich Tree from the template map. Annotate optional files with
the reason they are included (e.g., "Docker: Yes"). Display the tree
and prompt the developer to confirm, go back, or cancel.

---

### Component 5: Post-Generation Validation

#### [NEW] [validator.py](file:///e:/open%20source%20projects/pysnap/pysnap/validator.py)

After generation:

1. Run `python -m py_compile` on every generated `.py` file.
2. If tests were included, run `pytest` in the generated project.
3. Report results with Rich panels (green for pass, red with details
   for failures).

---

### Component 6: Plugin System

#### [NEW] [plugins.py](file:///e:/open%20source%20projects/pysnap/pysnap/plugins.py)

Discover plugins via `importlib.metadata.entry_points(group=
"pysnap.plugins")`. Each entry point returns a dict with `type`
(framework, database, addon), `name`, `template_path`, and optional
`prompts`. Validate no name conflicts with built-in options. Merge
plugin-provided options into the prompt flow.

---

### Component 7: Community Templates

#### [NEW] [registry.py](file:///e:/open%20source%20projects/pysnap/pysnap/registry.py)

Fetch `registry/templates.json` from the pysnap GitHub repo over HTTPS.
Parse entries (name, description, framework, url, stars). Support search
by keyword and filter by framework. Cache the registry locally with a
TTL.

#### [NEW] [community.py](file:///e:/open%20source%20projects/pysnap/pysnap/community.py)

Implement `pysnap use <url> <name>`. Clone the Git repo to a temp dir,
validate it contains a `template.json` manifest, run the standard
prompt + generation flow using the community template, then clean up
the clone.

---

### Component 8: Framework Templates

#### [MODIFY] [templates/fastapi/](file:///e:/open%20source%20projects/pysnap/pysnap/templates/fastapi)

Add `template.json` manifest. Add missing templates: `.env.example.j2`,
`.gitignore.j2`, `.github/workflows/ci.yml.j2`, `.dockerignore.j2`.
Verify all existing templates render correctly and produce runnable
code.

#### [NEW] [templates/django/](file:///e:/open%20source%20projects/pysnap/pysnap/templates/django)

Full Django template set: `manage.py.j2`, `settings.py.j2`,
`urls.py.j2`, `views.py.j2`, `models.py.j2`, `wsgi.py.j2`,
`asgi.py.j2`, health check view, auth views (if selected), Docker/CI
files, tests, `pyproject.toml.j2`, `template.json`.

#### [NEW] [templates/flask/](file:///e:/open%20source%20projects/pysnap/pysnap/templates/flask)

Full Flask template set: `app.py.j2`, `config.py.j2`, `routes/`,
`models/`, health check blueprint, auth blueprint (if selected),
Docker/CI files, tests, `pyproject.toml.j2`, `template.json`.

#### [NEW] [\_shared/](file:///e:/open%20source%20projects/pysnap/pysnap/_shared)

Shared template fragments for `.gitignore`, `.env.example`, Dockerfile,
docker-compose, and CI workflows. Framework-specific templates include
these via Jinja2 `{% include %}` or copy them as static files.

---

### Component 9: Configuration

#### [NEW] [config.py](file:///e:/open%20source%20projects/pysnap/pysnap/config.py)

Internal constants: registry URL, plugin entry point group name,
supported frameworks list, supported databases list, default options,
`.pysnap.json` schema version.

---

### Component 10: Packaging Updates

#### [MODIFY] [pyproject.toml](file:///e:/open%20source%20projects/pysnap/pyproject.toml)

Bump version to `1.0.0`. Add `[project.optional-dependencies] dev`
with pytest, pytest-cov, ruff. Ensure `[tool.hatch.build.targets.wheel]`
includes the `templates/` and `_shared/` directories. Add minimum
Python version to `>=3.11`.

---

### Component 11: Test Suite

#### [NEW] [tests/](file:///e:/open%20source%20projects/pysnap/tests)

Full pytest test suite for pysnap itself:

- `conftest.py` -- shared fixtures: `tmp_project_dir` (uses `tmp_path`),
  `mock_options` factory, `run_pysnap` CLI runner helper.
- `test_create.py` -- test interactive + non-interactive create for all
  3 frameworks with various option combos. Assert file existence, file
  content (no leaked Jinja2 tags), and py_compile success.
- `test_generator.py` -- unit tests for template rendering, template
  map building, Ctrl+C cleanup.
- `test_preview.py` -- test tree output includes annotated optional
  files.
- `test_validator.py` -- test py_compile pass/fail detection, pytest
  runner.
- `test_plugins.py` -- test plugin discovery with mock entry points.
- `test_registry.py` -- test registry fetch, search, caching.
- `test_manifest.py` -- test .pysnap.json read/write roundtrip.
- `test_add.py` -- test adding components to existing projects.
- `test_update.py` -- test diffing and updating infrastructure files.
- `test_templates_cmd.py` -- test list and search output formatting.

---

## Verification Plan

### Automated Tests

All tests run via a single command from the repository root:

```bash
pytest tests/ -v --tb=short
```

For coverage:

```bash
pytest tests/ -v --cov=pysnap --cov-report=term-missing
```

Key test strategies:

1. **Create command tests** (`tests/test_create.py`): Use Typer's
   `CliRunner` to invoke `pysnap create test-project --framework
fastapi --db sqlite --tests --no-auth --no-docker --no-ci --pm pip`
   into `tmp_path`. Assert generated files exist, contain expected
   content (no `{{ }}` or `{% %}` markers), and pass `py_compile`.

2. **Cross-framework matrix**: Parametrize create tests across
   `(fastapi, django, flask)` x `(sqlite, postgresql, none)` x
   `(auth/no-auth)` to catch template rendering errors.

3. **Plugin tests** (`tests/test_plugins.py`): Mock
   `importlib.metadata.entry_points` to inject a fake plugin. Verify
   it appears in prompt choices and that name-conflict detection works.

4. **Registry tests** (`tests/test_registry.py`): Mock HTTP responses
   to test search/filter logic without network calls.

5. **Manifest tests** (`tests/test_manifest.py`): Write and read back
   `.pysnap.json`, assert schema integrity.

6. **Update tests** (`tests/test_update.py`): Generate a project, modify
   an infrastructure file, simulate a template version bump, run update,
   and assert only infrastructure files changed.

### Manual Verification

1. **End-to-end scaffold test**: After implementation, manually run
   `pysnap create my-test-api` accepting all defaults. Then:
   - `cd my-test-api && pip install -e ".[dev]"`
   - `uvicorn app.main:app --reload` (verify 200 at `/api/health`)
   - `pytest` (verify tests pass)
2. **Non-interactive test**: Run `pysnap create my-api --framework
fastapi --db sqlite --auth --docker --ci --tests --pm uv` and verify
   it completes without any prompt.

3. **Preview test**: Run `pysnap create my-api`, complete prompts, and
   visually verify the tree preview appears before generation. Select
   "go back" and verify no files are written.

4. **Templates list test**: Run `pysnap templates list` and verify a
   formatted table shows FastAPI, Django, and Flask.
