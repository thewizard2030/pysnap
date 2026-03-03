# pysnap 🐍

> The `create-next-app` experience for Python

[![PyPI version](https://badge.fury.io/py/pysnap.svg)](https://badge.fury.io/py/pysnap)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**pysnap** scaffolds a fully wired FastAPI, Flask, or Django project in seconds —
batteries included: Docker, GitHub Actions CI/CD, async SQLAlchemy, Pydantic Settings, JWT auth, and pytest.

## Install

```bash
pip install pysnap
# or (recommended)
uv tool install pysnap
```

## Usage

```bash
pysnap create my-api
```

Interactive prompts guide you through framework, database, auth, Docker, CI/CD, and package manager choices.

## What Gets Generated

```
my-api/
├── app/
│   ├── api/routes/          # Route handlers
│   ├── core/config.py       # Pydantic Settings (typed .env)
│   ├── db/session.py        # Async SQLAlchemy session
│   ├── models/              # ORM models
│   ├── schemas/             # Pydantic schemas
│   └── main.py
├── tests/
│   ├── conftest.py
│   └── test_health.py
├── .github/workflows/ci.yml
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── .env.example
└── README.md
```

## Roadmap

- [x] FastAPI scaffolding
- [ ] Django scaffolding
- [ ] Flask scaffolding
- [ ] Community template registry (`pysnap use <template-url>`)

## Contributing

PRs welcome! Open an issue first for big changes.

## License

MIT
