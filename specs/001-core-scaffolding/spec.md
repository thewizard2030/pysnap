# Feature Specification: Pysnap v1.0 Core Scaffolding

**Feature Branch**: `001-core-scaffolding`
**Created**: 2026-03-04
**Status**: Draft
**Input**: User description: "Build pysnap v1.0 -- a CLI tool that scaffolds new Python backend projects interactively, eliminating 30-60 minutes of boilerplate setup."

## User Scenarios & Testing _(mandatory)_

### User Story 1 - Interactive Project Scaffolding (Priority: P1)

A Python developer runs `pysnap create my-api` and is walked through a
series of clear, single-question prompts to configure their project:
framework (FastAPI/Django/Flask), database (PostgreSQL/SQLite/none),
authentication (JWT yes/no), Docker (yes/no), CI/CD (yes/no), package
manager (uv/pip/Poetry), and test suite (yes/no). Each prompt has a
sensible default so the developer can accept it by pressing Enter. After
the prompts complete, pysnap generates the full project in a `my-api/`
directory. The project installs and runs with zero manual edits.

**Why this priority**: This is the entire reason pysnap exists. Without
reliable interactive scaffolding, no other feature matters.

**Independent Test**: Run `pysnap create test-project`, accept all
defaults, then install and start the generated project. The dev server
must start and a health-check endpoint must return 200 OK.

**Acceptance Scenarios**:

1. **Given** pysnap is installed and no `my-api/` directory exists,
   **When** the developer runs `pysnap create my-api` and accepts all
   defaults, **Then** a `my-api/` directory is created containing a
   valid Python project that installs and starts without errors.
2. **Given** the developer selects FastAPI + PostgreSQL + JWT auth +
   Docker + CI/CD + pytest, **When** generation completes, **Then** the
   project contains all selected components, `pip install -e .` succeeds,
   the dev server starts, auth endpoints exist, Dockerfile builds, and
   tests pass.
3. **Given** the developer selects Flask + no database + no auth + no
   Docker + no CI/CD + no tests, **When** generation completes, **Then**
   the project contains only the minimal Flask app and none of the
   optional components.
4. **Given** a directory named `my-api/` already exists, **When** the
   developer runs `pysnap create my-api`, **Then** pysnap warns the
   developer and asks for confirmation before overwriting or exits
   without changes.

---

### User Story 2 - Non-Interactive Scaffolding via Flags (Priority: P1)

A developer in a CI environment or automation script passes all
configuration options as command-line flags to skip interactive prompts.
For example: `pysnap create my-api --framework fastapi --db postgres
--auth --docker --ci --tests --pm uv`.

**Why this priority**: Critical for automation, team onboarding scripts,
reproducible builds, and documentation examples. Equally important as
interactive mode because it enables pysnap to be used in non-TTY
environments.

**Independent Test**: Run `pysnap create test-project --framework
fastapi --db postgres --auth` with no TTY attached. The project must
generate without any interactive prompt.

**Acceptance Scenarios**:

1. **Given** all required flags are provided, **When** the developer
   runs the command, **Then** pysnap generates the project without any
   interactive prompt.
2. **Given** some flags are provided and some are missing, **When** the
   developer runs the command in an interactive terminal, **Then** pysnap
   prompts only for the missing options.
3. **Given** all flags are provided and no TTY is attached, **When** the
   developer runs the command, **Then** pysnap generates the project
   using the provided flags plus defaults for any unspecified options,
   with no prompt attempt.

---

### User Story 3 - Live Preview Before Generation (Priority: P2)

Before files are written, the developer sees a tree view of every file
and folder that will be created, with annotations indicating why each
optional file is included (e.g., "Dockerfile -- included because you
selected Docker: Yes"). The developer can confirm to proceed or go back
to change their choices.

**Why this priority**: Builds trust with cautious developers who want to
understand what pysnap will write to disk before it happens. Critical
for adoption.

**Independent Test**: Run `pysnap create test-project`, complete all
prompts, and verify the preview tree is displayed before any files are
written. Selecting "go back" must return to prompts without writing
files.

**Acceptance Scenarios**:

1. **Given** the developer has completed all prompts, **When** the
   preview is displayed, **Then** it shows every file that will be
   created in a tree format with annotations for optional files.
2. **Given** the preview is displayed, **When** the developer selects
   "go back", **Then** they are returned to the prompt flow and no
   files are written.
3. **Given** the preview is displayed, **When** the developer confirms,
   **Then** the project is generated exactly as shown in the preview.

---

### User Story 4 - Post-Generation Validation (Priority: P2)

After scaffolding completes, pysnap automatically validates the generated
project: dependencies resolve, the main entry point is importable, and
(if tests were included) the test suite passes. If any step fails, pysnap
reports exactly what failed and why.

**Why this priority**: Guarantees the "zero manual edits" promise.
Catching a broken project at generation time prevents developer
frustration.

**Independent Test**: Generate a project, then verify pysnap runs its
validation checks and reports success. Intentionally corrupt a template
and verify pysnap reports the specific failure.

**Acceptance Scenarios**:

1. **Given** a project was generated with default settings, **When**
   validation runs, **Then** all checks pass and pysnap reports success.
2. **Given** a generated project has an unresolvable dependency, **When**
   validation runs, **Then** pysnap reports the specific dependency that
   failed and suggests a fix.
3. **Given** tests were included and one test fails, **When** validation
   runs, **Then** pysnap reports the failing test name and output.

---

### User Story 5 - List Available Templates (Priority: P2)

A developer runs `pysnap templates list` and sees a formatted table of
all available framework templates, including the framework name,
description, and which optional features each supports.

**Why this priority**: Helps developers understand their options before
committing to a scaffold command. Low implementation effort, high
discoverability value.

**Independent Test**: Run `pysnap templates list` and verify it displays
at least three framework templates (FastAPI, Django, Flask) with
descriptions.

**Acceptance Scenarios**:

1. **Given** pysnap is installed, **When** the developer runs
   `pysnap templates list`, **Then** a formatted table shows all
   built-in templates with name, description, and supported features.
2. **Given** a plugin is installed that adds a new template, **When**
   the developer runs `pysnap templates list`, **Then** the plugin
   template appears in the list alongside built-in templates.

---

### User Story 6 - Community Template from URL (Priority: P3)

A developer scaffolds a project from a community-authored template hosted
in a public Git repository by running `pysnap use <git-url> my-project`.
The template follows the same Jinja2 structure as built-in templates, so
contributors author templates using familiar conventions.

**Why this priority**: Enables the ecosystem growth that is pysnap's
long-term competitive advantage. Other tools lack a unified community
template experience.

**Independent Test**: Host a minimal valid template in a test Git
repository, run `pysnap use <url> test-project`, and verify the project
is generated correctly.

**Acceptance Scenarios**:

1. **Given** a valid community template exists at a public Git URL,
   **When** the developer runs `pysnap use <url> my-project`, **Then**
   the template is cloned, prompts are presented per the template
   manifest, and the project is generated.
2. **Given** the URL points to an invalid or non-existent repository,
   **When** the developer runs the command, **Then** pysnap displays a
   clear error message explaining the failure.
3. **Given** the cloned repository does not contain a valid pysnap
   template manifest, **When** processing begins, **Then** pysnap
   reports that the repository is not a valid pysnap template.

---

### User Story 7 - Browse and Search Community Templates (Priority: P3)

A developer runs `pysnap templates search <keyword>` to discover
community templates from a curated public registry. Results show
template name, description, framework, and star count. The registry is
open for anyone to submit templates via pull request.

**Why this priority**: Discoverability is essential for ecosystem growth.
Without search, community templates are invisible unless the developer
already knows the URL.

**Independent Test**: Run `pysnap templates search fastapi` and verify
results are returned from the registry with name, description, and star
count.

**Acceptance Scenarios**:

1. **Given** the registry contains templates tagged with "fastapi",
   **When** the developer runs `pysnap templates search fastapi`,
   **Then** matching templates are displayed with name, description,
   framework, and star count.
2. **Given** a search term matches no templates, **When** the developer
   runs the command, **Then** pysnap displays "No templates found" and
   suggests broadening the search.

---

### User Story 8 - Add Boilerplate to Existing Project (Priority: P3)

A developer working on an existing Python project runs `pysnap add
docker` (or `ci`, `auth`, `tests`, etc.) to add a specific piece of
boilerplate to their project without scaffolding a new one. This is an
additive operation that does not overwrite existing files.

**Why this priority**: Dramatically increases the addressable user base.
Most developers discover pysnap mid-project and want to adopt pieces of
it without starting from scratch.

**Independent Test**: Create a minimal Python project manually, run
`pysnap add docker`, and verify a Dockerfile and docker-compose.yml are
created without modifying any existing files.

**Acceptance Scenarios**:

1. **Given** an existing Python project without Docker files, **When**
   the developer runs `pysnap add docker`, **Then** a Dockerfile and
   docker-compose.yml are created in the project root.
2. **Given** an existing project that already has a Dockerfile, **When**
   the developer runs `pysnap add docker`, **Then** pysnap warns that
   the file exists and asks for confirmation before overwriting.
3. **Given** an existing project, **When** the developer runs
   `pysnap add tests`, **Then** a `tests/` directory with conftest.py
   and a sample test is created without modifying existing project files.

---

### User Story 9 - Update a Scaffolded Project (Priority: P3)

A developer who previously scaffolded a project with pysnap runs
`pysnap update` to pull in improvements from newer built-in template
versions (updated dependencies, improved CI workflows, new Dockerfile
base images) while preserving their application code changes. Only
infrastructure files are eligible for updates; application code is never
touched.

**Why this priority**: A scaffolded project is only as good as its
maintenance story. Developers need a way to stay current without manually
diffing files.

**Independent Test**: Scaffold a project, modify an application file and
an infrastructure file, simulate a template update, run `pysnap update`,
and verify that the infrastructure file is updated while the application
file is preserved.

**Acceptance Scenarios**:

1. **Given** a project was scaffolded with pysnap and the template has
   newer versions of infrastructure files, **When** the developer runs
   `pysnap update`, **Then** infrastructure files are updated and
   application code files are untouched.
2. **Given** the developer has modified an infrastructure file, **When**
   `pysnap update` detects a conflict, **Then** pysnap shows a diff and
   asks the developer how to resolve it (keep mine, accept theirs, or
   merge manually).
3. **Given** no updates are available, **When** the developer runs
   `pysnap update`, **Then** pysnap reports that the project is already
   up to date.

---

### User Story 10 - Plugin System for Custom Generators (Priority: P3)

An advanced user or company installs a pysnap plugin (a standard Python
package that declares a `pysnap.plugins` entry point) to register a new
framework template, database option, or add-on (Celery, Redis, Stripe).
Installed plugins are discovered automatically and appear in interactive
prompts alongside built-in options.

**Why this priority**: Enables enterprise adoption and framework-community
integration. Plugin authors and companies can distribute their own
opinionated starters without forking pysnap.

**Independent Test**: Install a test plugin package that registers a
"custom-framework" template, run `pysnap create test-project`, and
verify "custom-framework" appears as a framework choice in the prompts.

**Acceptance Scenarios**:

1. **Given** a plugin is installed that registers a new framework
   template, **When** the developer runs `pysnap create`, **Then** the
   new framework appears as an option in the framework prompt.
2. **Given** a plugin is installed that registers a new database option,
   **When** the developer runs `pysnap create`, **Then** the new
   database appears as an option in the database prompt.
3. **Given** no plugins are installed, **When** the developer runs
   `pysnap create`, **Then** only the built-in options are displayed.

---

### Edge Cases

- What happens when the developer has no internet connection and tries
  to use a community template URL? Pysnap MUST display a clear offline
  error and suggest using built-in templates instead.
- What happens when the target directory is not writable? Pysnap MUST
  detect the permission error before starting generation and report it.
- What happens when the developer hits Ctrl+C during generation? Pysnap
  MUST clean up any partially written files so no broken project is left
  on disk.
- What happens when a plugin conflicts with a built-in option (e.g.,
  registers a framework named "fastapi")? Pysnap MUST reject the
  conflicting registration and warn the developer.
- What happens when `pysnap update` is run outside a pysnap-generated
  project? Pysnap MUST detect that no `.pysnap` metadata exists and
  report that this is not a pysnap project.
- What happens when the developer uses Python < 3.9 (pysnap's minimum)?
  Pysnap MUST fail early with a clear version requirement message.

## Requirements _(mandatory)_

### Functional Requirements

- **FR-001**: System MUST scaffold a complete, runnable Python project
  from a single `pysnap create <name>` command.
- **FR-002**: System MUST present one prompt per configuration option
  with a sensible default that can be accepted by pressing Enter.
- **FR-003**: System MUST support FastAPI, Django, and Flask as built-in
  framework options.
- **FR-004**: System MUST support PostgreSQL, SQLite, and "none" as
  database options.
- **FR-005**: System MUST optionally include JWT authentication with
  registration, login, and token refresh endpoints.
- **FR-006**: System MUST optionally include Docker and Docker Compose
  configuration.
- **FR-007**: System MUST optionally include a GitHub Actions CI/CD
  workflow.
- **FR-008**: System MUST support uv, pip, and Poetry as package manager
  options.
- **FR-009**: System MUST optionally include a pytest test suite with at
  least one passing test.
- **FR-010**: System MUST accept all configuration options as CLI flags
  for non-interactive use.
- **FR-011**: System MUST display a tree preview of all files to be
  generated before writing, with annotations for optional files.
- **FR-012**: System MUST allow the developer to go back from the
  preview to change choices without writing files.
- **FR-013**: System MUST validate the generated project after
  scaffolding (dependency resolution, entry point import, test suite
  pass).
- **FR-014**: System MUST display a formatted list of all available
  templates via `pysnap templates list`.
- **FR-015**: System MUST scaffold a project from a community template
  hosted at a Git URL via `pysnap use <url> <name>`.
- **FR-016**: System MUST search a curated public registry of community
  templates via `pysnap templates search <keyword>`.
- **FR-017**: System MUST add individual boilerplate components to an
  existing project via `pysnap add <component>` without overwriting
  existing files.
- **FR-018**: System MUST update infrastructure files in a previously
  scaffolded project via `pysnap update` while preserving application
  code.
- **FR-019**: System MUST discover and load plugins registered via the
  `pysnap.plugins` entry point group.
- **FR-020**: Generated projects MUST include a health-check endpoint
  returning 200 OK.
- **FR-021**: Generated projects MUST include typed configuration via
  environment variables and a `.env.example` file.
- **FR-022**: Generated projects MUST include a `.gitignore`, a README,
  and a `pyproject.toml`.
- **FR-023**: Generated projects with database support MUST include an
  async database connection helper and importable models.
- **FR-024**: Generated projects with auth MUST hash passwords and sign
  JWTs with expiration.
- **FR-025**: Generated projects with Docker MUST build successfully,
  and Docker Compose MUST start the app (with database service and
  health check if database was selected).
- **FR-026**: Generated projects with CI/CD MUST run lint and tests on
  push to main using the selected package manager.
- **FR-027**: System MUST clean up partially written files if generation
  is interrupted (Ctrl+C).
- **FR-028**: System MUST reject plugin registrations that conflict with
  built-in option names.
- **FR-029**: System MUST store metadata (`.pysnap/`) in generated
  projects to support `update` and project identification.

### Key Entities

- **Project**: A scaffolded Python project with a name, selected
  framework, selected options, and generation timestamp. Stored as a
  directory on the developer's filesystem.
- **Template**: A self-contained Jinja2 template directory with a
  manifest declaring name, description, prompts, defaults, and hooks.
  Can be built-in or community-authored.
- **Plugin**: A Python package that declares a `pysnap.plugins` entry
  point to register new templates, database options, or add-ons.
- **Registry Entry**: A record in the community template registry
  containing template name, description, framework, Git URL, and star
  count.
- **Configuration Choice**: A single configuration decision (e.g.,
  framework=fastapi) that drives conditional template rendering.

## Success Criteria _(mandatory)_

### Measurable Outcomes

- **SC-001**: A developer with no prior knowledge of pysnap goes from
  installation to a running project in under 2 minutes.
- **SC-002**: Every generated project installs and starts with zero
  manual edits, zero broken imports, and zero failing tests at the
  moment of generation.
- **SC-003**: A community contributor can author, publish, and have
  another developer use their template via pysnap in under 10 minutes.
- **SC-004**: The CLI is intuitive enough that a developer completes
  their first scaffold without reading any documentation.
- **SC-005**: All three framework templates (FastAPI, Django, Flask)
  generate projects that pass post-generation validation on the first
  attempt.
- **SC-006**: Non-interactive mode produces identical output to
  interactive mode given the same configuration choices.
- **SC-007**: The `pysnap add` command successfully adds a component to
  an existing project without modifying any pre-existing files.
- **SC-008**: The `pysnap update` command correctly updates
  infrastructure files while leaving application code unchanged.

## Assumptions

- The community template registry will be a public GitHub repository
  containing a JSON or TOML index file. Template authors submit new
  entries via pull request.
- pysnap stores a `.pysnap/` metadata directory inside each generated
  project to track which template version was used, enabling the
  `update` command.
- Generated projects target Python 3.11+ for application code, even
  though pysnap itself supports Python 3.9+.
- The plugin system uses Python's standard `importlib.metadata` entry
  points for discovery, requiring no custom registration beyond a
  `pyproject.toml` entry in the plugin package.
- The `update` command distinguishes infrastructure files from
  application code using a manifest of file paths stored in `.pysnap/`
  metadata at generation time.
