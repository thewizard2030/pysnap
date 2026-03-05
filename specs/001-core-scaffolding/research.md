# Research: Pysnap v1.0 Core Scaffolding

**Phase**: 0 (Outline & Research)
**Branch**: `001-core-scaffolding`

## Decision 1: Template Manifest Format

**Decision**: Each framework template directory contains a `template.json`
file that declares the template's metadata and file mapping.

**Rationale**: A declarative manifest decouples the generation engine from
hardcoded file paths (as currently done in `_get_template_map`). This
enables the plugin system and community templates to use the same
rendering pipeline without code changes. JSON is chosen over TOML/YAML
because it requires no additional dependency (Python's `json` module).

**Alternatives considered**:

- TOML manifest: Would require `tomllib` (Python 3.11+ only for
  reading, but writing needs `tomli-w`). Adds dependency complexity.
- Python module manifest: Would require importing arbitrary code from
  community templates, raising security concerns.
- Convention-based (no manifest): Would require the engine to infer
  output paths from template paths, which is fragile and limits
  customization.

**Schema**:

```json
{
  "name": "fastapi",
  "display_name": "FastAPI",
  "description": "Async FastAPI project with Pydantic, SQLAlchemy, and uvicorn",
  "version": "1.0.0",
  "files": {
    "always": {
      "main.py.j2": "app/main.py",
      "core/config.py.j2": "app/core/config.py",
      "api/routes/health.py.j2": "app/api/routes/health.py",
      "pyproject.toml.j2": "pyproject.toml",
      "README.md.j2": "README.md"
    },
    "when_database": {
      "db/session.py.j2": "app/db/session.py",
      "db/base.py.j2": "app/db/base.py"
    },
    "when_auth": {
      "core/security.py.j2": "app/core/security.py",
      "api/routes/auth.py.j2": "app/api/routes/auth.py"
    },
    "when_docker": {
      "Dockerfile.j2": "Dockerfile",
      "docker-compose.yml.j2": "docker-compose.yml"
    },
    "when_tests": {
      "tests/conftest.py.j2": "tests/conftest.py",
      "tests/test_health.py.j2": "tests/test_health.py"
    },
    "when_ci": {
      ".github/workflows/ci.yml.j2": ".github/workflows/ci.yml"
    }
  },
  "prompts": [],
  "hooks": {
    "post_generate": []
  }
}
```

---

## Decision 2: Plugin Discovery Mechanism

**Decision**: Use Python entry points with group name `pysnap.plugins`.
Plugins declare entry points in their `pyproject.toml`:

```toml
[project.entry-points."pysnap.plugins"]
my-template = "my_plugin:register"
```

The `register` function returns a dict conforming to the plugin schema.

**Rationale**: Entry points are the standard Python mechanism for plugin
discovery. They work automatically on install, require no configuration
file editing by the user, and are supported by all major build backends
(hatchling, setuptools, flit, poetry).

**Alternatives considered**:

- Config file registration (e.g., `~/.pysnap/plugins.json`): Requires
  manual user action. Fragile.
- Namespace packages: Overly complex for this use case and would
  require a fixed package naming convention.
- Stevedore library: Adds a dependency for functionality that
  `importlib.metadata` provides natively.

---

## Decision 3: Community Registry Architecture

**Decision**: A static JSON file hosted at
`https://raw.githubusercontent.com/<org>/pysnap/main/registry/templates.json`.
Fetched over HTTPS at runtime. No backend server required.

**Rationale**: A static JSON file in the repository is the simplest
possible registry. It requires zero infrastructure, is versioned in Git,
and can be updated by anyone via pull request. This matches the user
description exactly.

**Alternatives considered**:

- PyPI-based registry: Requires every template to be a published
  package. Too heavy for simple templates.
- Dedicated API server: Adds infrastructure cost and operational burden.
  Unnecessary at this scale.
- GitHub API search: Rate-limited, requires GitHub tokens for reliable
  use, and cannot curate which templates appear.

**Schema** (per entry):

```json
{
  "name": "saas-starter",
  "description": "SaaS API starter with Stripe, auth, and multi-tenancy",
  "framework": "fastapi",
  "url": "https://github.com/user/pysnap-saas-template",
  "stars": 142,
  "author": "user",
  "tags": ["saas", "stripe", "multi-tenant"]
}
```

---

## Decision 4: Update Mechanism (Diffing Approach)

**Decision**: Use `.pysnap.json` manifest in the project root to record
template name, version, and user choices. On `pysnap update`:

1. Read the manifest to determine the original template and options.
2. Re-render only infrastructure files (those listed in the manifest's
   `infrastructure_files` array) using the current template version.
3. For each file, show a unified diff between the current file and the
   newly rendered version.
4. Prompt the developer: keep current, accept new, or skip.

**Rationale**: A manifest-based approach is simple, requires no database,
and gives pysnap all the information it needs to re-render. Showing diffs
before writing respects the developer's autonomy and prevents surprises.

**Alternatives considered**:

- Git-based diffing (three-way merge): More powerful but requires the
  generated project to be a Git repo (not always the case) and is
  significantly more complex to implement.
- Full re-generation with overwrite protection: Would require
  maintaining a "do not touch" list and is error-prone.

---

## Decision 5: Shared Template Fragments

**Decision**: Common files that are framework-agnostic (`.gitignore`,
`.env.example`, Dockerfile, docker-compose, CI workflow) are stored in
`pysnap/_shared/` and referenced by framework templates via Jinja2
`{% include %}` directives or copied directly by the generation engine.

**Rationale**: Avoids duplicating identical files across FastAPI, Django,
and Flask template directories. Changes to shared infrastructure files
(e.g., upgrading the Python base image in Dockerfile) only need to be
made once.

**Alternatives considered**:

- Full duplication across frameworks: Simpler but leads to drift and
  maintenance burden.
- Post-processing step to inject shared files: More complex and harder
  to reason about.

---

## Decision 6: Non-Interactive Mode Strategy

**Decision**: Each configuration option on `pysnap create` has a
corresponding CLI flag. If a flag is provided, its prompt is skipped.
If all flags are provided or `sys.stdin.isatty()` returns False, all
prompts are skipped and defaults fill any unspecified options.

**Rationale**: This is the standard pattern used by `create-next-app`
and similar tools. It enables CI usage, scripting, and documentation
examples.

---

## Decision 7: Ctrl+C Cleanup

**Decision**: Register an `atexit` handler and wrap the generation loop
in a try/finally. If generation is interrupted, delete the partially
created project directory.

**Rationale**: A broken project directory is worse than no directory. The
user can always re-run pysnap.

---

## Decision 8: Post-Generation Validation Steps

**Decision**: After generation:

1. Run `python -m py_compile <file>` on every `.py` file in the
   generated project to catch syntax errors and import issues.
2. If tests were included, run `pytest` in the generated project
   directory (after installing dependencies).
3. Report results using Rich panels.

**Rationale**: These are the minimal set of checks that guarantee the
"zero manual edits" promise. `py_compile` catches syntax errors
without executing the code. Running pytest catches configuration and
import wiring issues.

**Note**: Full dependency installation and pytest run add ~10-30 seconds.
This is acceptable because it only runs once at generation time, and the
correctness guarantee is worth the wait.
