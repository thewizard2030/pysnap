<div align="center">

# pysnap

**The `create-next-app` experience for Python backend projects.**

Scaffold a fully wired FastAPI, Django, or Flask project in seconds -- not hours.

[![PyPI version](https://img.shields.io/pypi/v/pysnap?color=blue&label=PyPI)](https://pypi.org/project/pysnap/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-59%20passed-brightgreen)](https://github.com/pysnap-dev/pysnap/actions)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

</div>

---

Every Python developer knows the drill: new project, 45 minutes of boilerplate. Folder structure, config, Docker, CI, tests, auth -- all wired up by hand, every single time.

JavaScript solved this years ago with `create-next-app`. Python didn't have an equivalent. **Until now.**

```bash
pip install pysnap
pysnap create my-api
```

Answer a few prompts. Get a production-ready project. Start coding your actual features.

---

## What You Get

Every generated project includes:

- **Working code on first run** -- zero manual edits required
- **Health check endpoint** already wired and tested
- **pyproject.toml** with hatchling, typed config, and dev extras
- **pytest test suite** with fixtures and a passing test
- **Dockerfile + docker-compose** with multi-stage build and health checks
- **GitHub Actions CI** with lint + test pipeline
- **JWT authentication** (optional) with login, register, and refresh
- **SQLAlchemy 2 / Django ORM** with async support and migrations
- **.env.example** with documented config variables
- **.pysnap.json manifest** for future `pysnap update` upgrades

## Frameworks

<table>
<tr>
<td width="33%">

### FastAPI

Async API with Pydantic v2, SQLAlchemy 2, uvicorn

```bash
pysnap create my-api \
  --framework fastapi \
  --db postgresql \
  --auth --docker --ci
```

</td>
<td width="33%">

### Django

Classic Django with DRF, SimpleJWT, python-decouple

```bash
pysnap create my-app \
  --framework django \
  --db postgresql \
  --auth --docker --ci
```

</td>
<td width="33%">

### Flask

Minimal Flask with Blueprints, SQLAlchemy 2, factory pattern

```bash
pysnap create my-service \
  --framework flask \
  --db sqlite \
  --docker --ci
```

</td>
</tr>
</table>

## Generated Project Structure

```
my-api/
├── app/
│   ├── api/routes/          # Route handlers
│   ├── core/config.py       # Typed settings (.env)
│   ├── core/security.py     # JWT auth (optional)
│   ├── db/session.py        # Async database session
│   ├── models/              # ORM models
│   ├── schemas/             # Pydantic schemas
│   └── main.py              # App entrypoint
├── tests/
│   ├── conftest.py
│   └── test_health.py
├── .github/workflows/ci.yml
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── .env.example
├── .pysnap.json             # Manifest for `pysnap update`
└── README.md
```

## Install

```bash
# Recommended
uv tool install pysnap

# Or with pip
pip install pysnap
```

Requires Python 3.11+.

## Quick Start

### Interactive mode (guided prompts)

```bash
pysnap create my-api
```

### Non-interactive mode (CI-friendly)

```bash
pysnap create my-api \
  --framework fastapi \
  --db sqlite \
  --no-auth \
  --docker \
  --ci \
  --tests \
  --pm uv
```

### Preview before generating

```bash
pysnap create my-api
# Shows a file tree preview before writing anything
```

### Add features to existing projects

```bash
cd my-existing-project
pysnap add docker        # Add Dockerfile + docker-compose
pysnap add ci            # Add GitHub Actions workflow
pysnap add auth          # Add JWT authentication
pysnap add tests         # Add pytest boilerplate
```

### Update infrastructure files

```bash
pysnap update            # Interactive diff review
pysnap update --dry-run  # See changes without applying
pysnap update --accept-all
```

### Community templates

```bash
# Browse available templates
pysnap templates list
pysnap templates search "graphql"
```

## Plugin System

Third-party packages can register custom framework templates via Python entry points:

```toml
# In a plugin's pyproject.toml
[project.entry-points."pysnap.plugins"]
my-template = "my_package.plugin:register"
```

Plugins appear automatically in prompts after `pip install`.

## CLI Reference

| Command                             | Description                                        |
| ----------------------------------- | -------------------------------------------------- |
| `pysnap create <name>`              | Scaffold a new project                             |
| `pysnap add <component>`            | Add docker, ci, auth, or tests to existing project |
| `pysnap update`                     | Update infrastructure files from latest templates  |
| `pysnap templates list`             | List all available templates                       |
| `pysnap templates search <keyword>` | Search community template registry                 |
| `pysnap --version`                  | Show version                                       |

## Flags for `pysnap create`

| Flag                       | Values                         | Default                   |
| -------------------------- | ------------------------------ | ------------------------- |
| `--framework`, `-f`        | `fastapi`, `django`, `flask`   | `fastapi`                 |
| `--db`, `-d`               | `sqlite`, `postgresql`, `none` | `sqlite`                  |
| `--auth` / `--no-auth`     |                                | `--no-auth`               |
| `--docker` / `--no-docker` |                                | `--docker`                |
| `--ci` / `--no-ci`         |                                | `--ci`                    |
| `--tests` / `--no-tests`   |                                | `--tests`                 |
| `--pm`                     | `uv`, `pip`, `poetry`          | `uv`                      |
| `--output`, `-o`           | path                           | `.`                       |
| `--no-preview`             |                                | show preview              |
| `--no-validate`            |                                | validate after generation |

## Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

```bash
# Development setup
git clone https://github.com/pysnap-dev/pysnap.git
cd pysnap
pip install -e ".[dev]"
pytest
```

## License

[MIT](LICENSE)
