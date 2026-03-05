# Tasks: Pysnap v1.0 Core Scaffolding

**Input**: Design documents from `/specs/001-core-scaffolding/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Included -- the specification and constitution both mandate test coverage (Constitution Principle VI, spec FR-009).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `pysnap/` package at repository root, `tests/` at repository root
- Template files under `pysnap/templates/<framework>/`
- Shared template fragments under `pysnap/_shared/`

---

## Phase 1: Setup

**Purpose**: Project initialization, configuration constants, and packaging updates

- [ ] T001 Create `pysnap/config.py` with internal constants: registry URL, plugin entry point group name (`pysnap.plugins`), supported frameworks list, supported databases list, default options dict, `.pysnap.json` schema version, pysnap version
- [ ] T002 [P] Create `pysnap/commands/__init__.py` as empty package init
- [ ] T003 [P] Create `tests/__init__.py` and `tests/conftest.py` with shared fixtures: `tmp_project_dir` (uses `tmp_path`), `default_options` factory, `cli_runner` (Typer CliRunner wrapper)
- [ ] T004 Update `pyproject.toml`: bump version to `1.0.0`, change `requires-python` to `>=3.11`, add `[project.optional-dependencies] dev` with pytest, pytest-cov, and ruff, ensure `[tool.hatch.build.targets.wheel]` includes `pysnap/templates/` and `pysnap/_shared/` via package data

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [ ] T005 Create `pysnap/manifest.py` with `write_manifest()` and `read_manifest()` functions for `.pysnap.json` (schema: pysnap_version, template, template_version, options, infrastructure_files, generated_at as ISO timestamp)
- [ ] T006 [P] Create `pysnap/templates/fastapi/template.json` manifest declaring name, display_name, description, version, and the full file mapping organized by condition groups (`always`, `when_database`, `when_auth`, `when_docker`, `when_tests`, `when_ci`) per the schema in data-model.md
- [ ] T007 Refactor `pysnap/generator.py`: replace hardcoded `_get_template_map()` with `_load_template_map(template_dir)` that reads `template.json`, evaluates condition groups against options, and returns the file mapping. Add `atexit`/try-finally cleanup handler to remove partial project directory on Ctrl+C. After rendering, call `write_manifest()` to write `.pysnap.json` into the generated project root
- [ ] T008 [P] Create `pysnap/_shared/` directory with shared template fragments: `gitignore.j2`, `env_example.j2`, `Dockerfile.j2`, `docker-compose.yml.j2`, `ci.yml.j2`, `dockerignore.j2`
- [ ] T009 [P] Update existing FastAPI templates to use `{% include %}` for shared fragments where applicable (`.gitignore.j2` and `.env.example.j2` pull from `_shared/`), and verify all existing templates still render correctly with the new manifest-driven engine
- [ ] T010 [P] Create `tests/test_manifest.py` with tests: write/read roundtrip, schema field validation, ISO timestamp format
- [ ] T011 [P] Create `tests/test_generator.py` with tests: template map loading from `template.json`, Ctrl+C cleanup removes partial directory, `.pysnap.json` is written after generation

**Checkpoint**: Foundation ready -- template manifest system, generation engine, and shared fragments all working. User story implementation can now begin in parallel.

---

## Phase 3: User Story 1 -- Interactive Project Scaffolding (Priority: P1) MVP

**Goal**: A developer runs `pysnap create my-api`, answers interactive prompts, and gets a fully runnable project.

**Independent Test**: Run `pysnap create test-project` accepting defaults, then install and start the generated project. Health check must return 200 OK.

### Tests for User Story 1

> **Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T012 [P] [US1] Create `tests/test_create.py` with test: invoke `pysnap create test-project --framework fastapi --db sqlite --no-auth --docker --ci --tests --pm pip` via CliRunner into `tmp_path`, assert project directory exists, key files present (`app/main.py`, `pyproject.toml`, `tests/conftest.py`, `Dockerfile`), no Jinja2 markers (`{{ }}`, `{% %}`) in any generated file
- [ ] T013 [P] [US1] Add parametrized test in `tests/test_create.py`: matrix of `(fastapi, django, flask)` x `(sqlite, postgresql, none)` x `(auth/no-auth)`, assert all generated `.py` files pass `py_compile`

### Implementation for User Story 1

- [ ] T014 [US1] Refactor `pysnap/prompts.py`: accept a partial `options` dict (pre-filled from CLI flags), only prompt for keys that are `None`. Merge plugin-provided choices into framework/database selection lists. Return the complete options dict
- [ ] T015 [US1] Create `pysnap/commands/create.py`: extract create logic from `main.py`. Define all CLI flags (`--framework`, `--db`, `--auth/--no-auth`, `--docker/--no-docker`, `--ci/--no-ci`, `--tests/--no-tests`, `--pm`, `--output`, `--no-preview`, `--no-validate`). Detect non-TTY stdin with `sys.stdin.isatty()` to skip prompts. Call `ask_project_options()` for missing values, then call `generate_project()`
- [ ] T016 [US1] Refactor `pysnap/main.py`: remove inline `create` command body. Import and register `create` command from `pysnap/commands/create.py`. Keep Typer app definition, version callback, and console

**Checkpoint**: User Story 1 fully functional -- interactive + flag-based `pysnap create` works for FastAPI.

---

## Phase 4: User Story 2 -- Non-Interactive Scaffolding via Flags (Priority: P1)

**Goal**: A developer passes all options as CLI flags to skip interactive prompts entirely, enabling CI and automation use.

**Independent Test**: Run `pysnap create test-project --framework fastapi --db sqlite --no-auth --no-docker --no-ci --no-tests --pm pip` with no TTY, verify project generates without any prompt.

### Tests for User Story 2

- [ ] T017 [P] [US2] Add test in `tests/test_create.py`: invoke create with all flags provided, mock `sys.stdin.isatty()` to return `False`, assert no Questionary calls are made (mock `questionary.select` and `questionary.confirm` and assert they were not called)
- [ ] T018 [P] [US2] Add test in `tests/test_create.py`: invoke create with partial flags (only `--framework`), assert other prompts still fire while framework prompt is skipped

### Implementation for User Story 2

- [ ] T019 [US2] Update `pysnap/commands/create.py` to handle partial flags: construct a partial options dict from provided flags (with `None` for unprovided), pass to `ask_project_options()`. When all flags provided or no TTY, fill remaining `None` values with defaults from `pysnap/config.py` and skip prompts entirely
- [ ] T020 [US2] Add non-TTY detection in `pysnap/prompts.py`: if `sys.stdin.isatty()` returns `False` and an option is `None`, fill from defaults instead of prompting

**Checkpoint**: Non-interactive mode works. CI environments and scripts can use pysnap without interaction.

---

## Phase 5: User Story 3 -- Live Preview Before Generation (Priority: P2)

**Goal**: Before files are written, the developer sees a Rich Tree view of all files with annotations for optional files.

**Independent Test**: Run `pysnap create test-project`, complete prompts, verify tree preview displays. Select "go back" and verify no files written.

### Tests for User Story 3

- [ ] T021 [P] [US3] Create `tests/test_preview.py`: test `build_preview_tree()` returns a Rich Tree containing all files from a template map; test optional file annotations include the reason (e.g., "Docker: Yes"); test that the tree includes correct file count

### Implementation for User Story 3

- [ ] T022 [US3] Create `pysnap/preview.py` with `build_preview_tree(template_map, options)` that constructs a Rich Tree from the template map, annotating optional files with their condition (e.g., "Dockerfile -- included because Docker: Yes"). Add `show_preview(tree, console)` that renders the tree and prompts confirm/go-back/cancel via Questionary
- [ ] T023 [US3] Integrate preview into `pysnap/commands/create.py`: after options are collected and template map is built, call `show_preview()` unless `--no-preview` is set. If "go back" is selected, loop back to prompts. If "cancel", exit cleanly

**Checkpoint**: Preview displayed before generation. Developer can review and go back.

---

## Phase 6: User Story 4 -- Post-Generation Validation (Priority: P2)

**Goal**: After scaffolding, pysnap validates the project (py_compile all files, run pytest if tests included) and reports results.

**Independent Test**: Generate a project, verify validation runs and reports success. Corrupt a template to verify failure reporting.

### Tests for User Story 4

- [ ] T024 [P] [US4] Create `tests/test_validator.py`: test `validate_syntax()` returns pass for valid Python files and returns failure with file name for files with syntax errors; test `validate_tests()` detects passing/failing test suites

### Implementation for User Story 4

- [ ] T025 [US4] Create `pysnap/validator.py` with `validate_syntax(project_path)` (runs `py_compile` on all `.py` files, returns list of failures) and `validate_tests(project_path)` (runs `pytest` subprocess in the project dir if tests/ exists, captures exit code and output)
- [ ] T026 [US4] Add `report_validation(results, console)` to `pysnap/validator.py` that renders Rich panels: green panel for all-pass, red panel with details for each failure
- [ ] T027 [US4] Integrate validation into `pysnap/commands/create.py`: after generation completes, call `validate_syntax()` and optionally `validate_tests()` unless `--no-validate` is set. Set exit code 2 if validation fails

**Checkpoint**: Post-generation validation catches broken projects immediately.

---

## Phase 7: User Story 5 -- List Available Templates (Priority: P2)

**Goal**: `pysnap templates list` shows a formatted Rich table of all available templates.

**Independent Test**: Run `pysnap templates list`, verify FastAPI, Django, Flask appear with descriptions.

### Tests for User Story 5

- [ ] T028 [P] [US5] Create `tests/test_templates_cmd.py`: test `list` subcommand outputs a table containing all built-in template names (fastapi, django, flask) with their display names and descriptions

### Implementation for User Story 5

- [ ] T029 [US5] Create `pysnap/commands/templates_cmd.py` with a Typer subgroup `templates_app`. Implement `list` command: scan `pysnap/templates/*/template.json` for built-in templates, query plugin registry for plugin templates, render a Rich Table with columns: Name, Framework, Description, Source (Built-in / Plugin)
- [ ] T030 [US5] Register `templates_app` as a subcommand group in `pysnap/main.py` under the name `templates`

**Checkpoint**: `pysnap templates list` displays all available templates.

---

## Phase 8: User Story 6 -- Community Template from URL (Priority: P3)

**Goal**: `pysnap use <git-url> my-project` scaffolds from a community-hosted template.

**Independent Test**: Create a minimal valid template in a test fixture, run `pysnap use` against it, verify project generated.

### Tests for User Story 6

- [ ] T031 [P] [US6] Create `tests/test_community.py`: test `clone_template(url, tmp_dir)` clones a repo to a temp directory; test `validate_template(path)` returns True for a directory with valid `template.json` and False otherwise; test cleanup removes the cloned directory after generation

### Implementation for User Story 6

- [ ] T032 [US6] Create `pysnap/community.py` with `clone_template(url, dest)` (runs `git clone --depth 1` subprocess), `validate_template(path)` (checks for `template.json` and required schema fields), and `cleanup_clone(path)` (removes temp clone directory)
- [ ] T033 [US6] Create `pysnap use` command: add `use` command to `pysnap/main.py` that takes `template_url` and `project_name` arguments. Clone to temp dir, validate, load manifest, run prompt flow, generate, validate, clean up clone

**Checkpoint**: Community templates can be used via URL.

---

## Phase 9: User Story 7 -- Browse and Search Community Templates (Priority: P3)

**Goal**: `pysnap templates search <keyword>` queries the community registry and displays results.

**Independent Test**: Run `pysnap templates search fastapi`, verify results shown.

### Tests for User Story 7

- [ ] T034 [P] [US7] Create `tests/test_registry.py`: test `fetch_registry()` parses JSON response into list of `RegistryEntry` dicts; test `search_registry(entries, keyword)` filters by keyword in name, description, and tags; test `search_registry` with framework filter; mock HTTP responses to avoid network calls

### Implementation for User Story 7

- [ ] T035 [US7] Create `pysnap/registry.py` with `fetch_registry(url)` (HTTPS GET, parse JSON, cache to `~/.cache/pysnap/registry.json` with 1-hour TTL), `search_registry(entries, keyword, framework=None)` (filter by keyword match in name/description/tags and optional framework filter)
- [ ] T036 [US7] Add `search` subcommand to `pysnap/commands/templates_cmd.py`: accept `keyword` argument and optional `--framework` filter, call `fetch_registry()` then `search_registry()`, render Rich Table with columns: Name, Description, Framework, Stars, Author

**Checkpoint**: Community template discovery works from the terminal.

---

## Phase 10: User Story 8 -- Add Boilerplate to Existing Project (Priority: P3)

**Goal**: `pysnap add docker` adds Docker files to an existing project without overwriting.

**Independent Test**: Create a minimal project, run `pysnap add docker`, verify Dockerfile and docker-compose.yml created.

### Tests for User Story 8

- [ ] T037 [P] [US8] Create `tests/test_add.py`: test adding docker component creates `Dockerfile` and `docker-compose.yml`; test adding to a project that already has `Dockerfile` warns without `--force`; test `--force` overwrites without warning; test adding tests component creates `tests/` with conftest.py

### Implementation for User Story 8

- [ ] T038 [US8] Create `pysnap/commands/add.py`: implement `add` command with `component` argument (docker, ci, auth, tests). Auto-detect framework from `pyproject.toml` dependencies. Load the appropriate template's `template.json` and render only the files for the requested condition group. Check for existing files and warn before overwriting unless `--force`
- [ ] T039 [US8] Register `add` command in `pysnap/main.py`

**Checkpoint**: Developers can adopt pysnap pieces into existing projects.

---

## Phase 11: User Story 9 -- Update a Scaffolded Project (Priority: P3)

**Goal**: `pysnap update` re-renders infrastructure files and shows diffs before writing.

**Independent Test**: Generate a project, simulate template version bump, run `pysnap update`, verify infrastructure updated and app code untouched.

### Tests for User Story 9

- [ ] T040 [P] [US9] Create `tests/test_update.py`: test update detects `.pysnap.json` and re-renders infrastructure files; test update shows diff for changed files; test update preserves application code files; test `--dry-run` shows diffs without writing; test error when `.pysnap.json` is missing

### Implementation for User Story 9

- [ ] T041 [US9] Create `pysnap/commands/update.py`: implement `update` command. Read `.pysnap.json` via `read_manifest()`. Re-render only files listed in `infrastructure_files` using original options. For each file, compute unified diff between current and re-rendered content. Display diff with Rich Syntax panel. Prompt per-file: accept, skip, or accept-all. Support `--accept-all` and `--dry-run` flags
- [ ] T042 [US9] Register `update` command in `pysnap/main.py`

**Checkpoint**: Infrastructure files can be updated while preserving application code.

---

## Phase 12: User Story 10 -- Plugin System for Custom Generators (Priority: P3)

**Goal**: Installed plugins register new templates/options and appear in prompts automatically.

**Independent Test**: Install a mock plugin, run `pysnap create`, verify new framework appears in prompts.

### Tests for User Story 10

- [ ] T043 [P] [US10] Create `tests/test_plugins.py`: test `discover_plugins()` returns plugins from mocked `importlib.metadata.entry_points`; test name-conflict detection rejects a plugin registering "fastapi"; test plugin-provided template appears in framework choices

### Implementation for User Story 10

- [ ] T044 [US10] Create `pysnap/plugins.py` with `discover_plugins()`: call `importlib.metadata.entry_points(group="pysnap.plugins")`, invoke each entry point to get a `PluginRegistration` dict, validate no name conflicts with built-in options (error with warning if conflict), return list of valid plugins
- [ ] T045 [US10] Integrate plugins into prompt flow in `pysnap/prompts.py`: call `discover_plugins()`, append plugin framework/database names to the respective Questionary choice lists. Integrate into `pysnap/commands/templates_cmd.py` list command to show plugin templates

**Checkpoint**: Plugin system works end-to-end.

---

## Phase 13: Django and Flask Templates

**Purpose**: Add the remaining two built-in framework templates to achieve feature completeness.

- [ ] T046 [P] Create `pysnap/templates/django/template.json` manifest with full file mapping (condition groups matching FastAPI structure)
- [ ] T047 [P] Create `pysnap/templates/flask/template.json` manifest with full file mapping
- [ ] T048 [P] Create Django template files in `pysnap/templates/django/`: `manage.py.j2`, `settings.py.j2`, `urls.py.j2`, `wsgi.py.j2`, `asgi.py.j2`, `views/health.py.j2`, `pyproject.toml.j2`, `README.md.j2`, `app/__init__.py.j2`. Add conditional templates: `models/user.py.j2` and `views/auth.py.j2` (when_auth), `db/session.py.j2` (when_database), `tests/conftest.py.j2` and `tests/test_health.py.j2` (when_tests), `Dockerfile.j2` and `docker-compose.yml.j2` (when_docker), `.github/workflows/ci.yml.j2` (when_ci)
- [ ] T049 [P] Create Flask template files in `pysnap/templates/flask/`: `app.py.j2`, `config.py.j2`, `routes/__init__.py.j2`, `routes/health.py.j2`, `pyproject.toml.j2`, `README.md.j2`. Add conditional templates: `models/user.py.j2` and `routes/auth.py.j2` (when_auth), `db/session.py.j2` (when_database), `tests/conftest.py.j2` and `tests/test_health.py.j2` (when_tests), `Dockerfile.j2` and `docker-compose.yml.j2` (when_docker), `.github/workflows/ci.yml.j2` (when_ci)
- [ ] T050 Add parametrized tests in `tests/test_create.py` to verify Django and Flask templates generate runnable projects (py_compile on all generated `.py` files, no Jinja2 marker leaks)

**Checkpoint**: All three framework templates (FastAPI, Django, Flask) fully functional.

---

## Phase 14: Polish & Cross-Cutting Concerns

**Purpose**: Final quality pass across all user stories

- [ ] T051 [P] Update `pysnap/__init__.py` to set `__version__ = "1.0.0"`
- [ ] T052 [P] Update `README.md` at repository root with v1.0 feature list, all command examples from quickstart.md, installation instructions for `uv tool install pysnap` and `pip install pysnap`
- [ ] T053 Verify all existing FastAPI templates still produce runnable projects with the refactored generator engine (run integration test: generate, install, import check)
- [ ] T054 [P] Add community template registry scaffold: create `registry/templates.json` at repo root with 1-2 example entries (placeholder URLs) and a `registry/README.md` explaining how to submit templates
- [ ] T055 [P] Ensure all `--help` output across all commands is self-documenting (review and improve Typer help strings in `main.py` and all `commands/*.py` modules)
- [ ] T056 Run full test suite with coverage: `pytest tests/ -v --cov=pysnap --cov-report=term-missing`. Identify and fill coverage gaps to reach >= 90% line coverage
- [ ] T057 Run `ruff check pysnap/ tests/` and `ruff format --check pysnap/ tests/`. Fix all lint and formatting issues
- [ ] T058 Run quickstart.md validation: manually walk through the quickstart guide top to bottom to confirm every command works as documented

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies -- can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion -- BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Phase 2 -- core create flow
- **US2 (Phase 4)**: Depends on US1 (extends create command with non-interactive mode)
- **US3 (Phase 5)**: Depends on Phase 2 (template map needed for preview tree)
- **US4 (Phase 6)**: Depends on Phase 2 (needs generated project to validate)
- **US5 (Phase 7)**: Depends on Phase 2 (reads `template.json` manifests)
- **US6 (Phase 8)**: Depends on Phase 2 (uses generation engine)
- **US7 (Phase 9)**: Depends on Phase 2 (registry is independent of create flow)
- **US8 (Phase 10)**: Depends on Phase 2 (uses generation engine)
- **US9 (Phase 11)**: Depends on Phase 2 + T005 manifest (reads `.pysnap.json`)
- **US10 (Phase 12)**: Depends on Phase 2 (integrates with prompt flow)
- **Django/Flask (Phase 13)**: Depends on Phase 2 (uses manifest-driven engine)
- **Polish (Phase 14)**: Depends on all desired user stories being complete

### User Story Dependencies

- **US1 (P1)**: Can start after Phase 2 -- no dependency on other stories
- **US2 (P1)**: Depends on US1 (extends the create command)
- **US3 (P2)**: Independent of US1 after Phase 2, but logically integrates into create flow
- **US4 (P2)**: Independent of US1 after Phase 2, but integrates into create flow
- **US5 (P2)**: Fully independent after Phase 2
- **US6 (P3)**: Fully independent after Phase 2
- **US7 (P3)**: Fully independent after Phase 2
- **US8 (P3)**: Independent after Phase 2
- **US9 (P3)**: Independent after Phase 2 (requires manifest module from T005)
- **US10 (P3)**: Independent after Phase 2

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Models/data before services
- Services before commands
- Core implementation before command registration
- Story complete before moving to next priority

### Parallel Opportunities

- All Phase 1 tasks marked [P] can run in parallel
- All Phase 2 tasks marked [P] can run in parallel
- After Phase 2, US3/US4/US5/US6/US7/US8/US9/US10 can all start in parallel
- US2 must wait for US1 completion
- Django and Flask templates (Phase 13) can be built in parallel with user story work
- All test files marked [P] within a phase can run in parallel

---

## Parallel Example: Phase 2

```bash
# Launch parallelizable foundational tasks together:
Task: "Create fastapi/template.json manifest" (T006)
Task: "Create _shared/ directory with shared fragments" (T008)
Task: "Update existing FastAPI templates for shared includes" (T009)
Task: "Create tests/test_manifest.py" (T010)
Task: "Create tests/test_generator.py" (T011)
```

## Parallel Example: After Phase 2

```bash
# Launch independent user stories in parallel:
Task: US3 "Preview system" (T021-T023)
Task: US4 "Validation system" (T024-T027)
Task: US5 "Templates list command" (T028-T030)
Task: US7 "Registry search" (T034-T036)
Task: US10 "Plugin system" (T043-T045)
Task: Phase 13 "Django/Flask templates" (T046-T050)
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL -- blocks all stories)
3. Complete Phase 3: User Story 1 (Interactive Create)
4. Complete Phase 4: User Story 2 (Non-Interactive Create)
5. **STOP and VALIDATE**: Test full create flow end-to-end
6. Ship 1.0.0-alpha with just create command

### Incremental Delivery

1. Setup + Foundational -> Foundation ready
2. US1 + US2 -> Core create works -> Ship alpha
3. US3 + US4 -> Preview + Validation -> Ship beta
4. US5 -> Templates list -> Ship beta.2
5. Phase 13 (Django/Flask) -> Full framework coverage -> Ship RC
6. US6 + US7 -> Community templates -> Ship RC.2
7. US8 + US9 + US10 -> Add/Update/Plugins -> Ship 1.0.0
8. Phase 14: Polish -> Final 1.0.0 release

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
