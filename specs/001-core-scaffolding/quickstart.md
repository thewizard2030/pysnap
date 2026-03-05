# Quickstart: Pysnap v1.0

**Phase**: 1 (Design & Contracts)
**Branch**: `001-core-scaffolding`

## Prerequisites

- Python 3.11+
- Git (for community templates and development)

## Install pysnap

```bash
# Recommended
uv tool install pysnap

# Or via pip
pip install pysnap
```

## Create your first project

```bash
pysnap create my-api
```

Follow the interactive prompts (or press Enter to accept defaults).

## Run the generated project

```bash
cd my-api
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/api/health` to verify.

## Run tests

```bash
cd my-api
pytest
```

## Non-interactive scaffolding

```bash
pysnap create my-api \
  --framework fastapi \
  --db postgresql \
  --auth \
  --docker \
  --ci \
  --tests \
  --pm uv
```

## List available templates

```bash
pysnap templates list
```

## Use a community template

```bash
pysnap use https://github.com/user/pysnap-saas-template my-saas-app
```

## Search community templates

```bash
pysnap templates search "saas"
pysnap templates search "graphql" --framework fastapi
```

## Add boilerplate to an existing project

```bash
cd my-existing-project
pysnap add docker
pysnap add ci
pysnap add tests
```

## Update infrastructure files

```bash
cd my-api
pysnap update
```

## Development Setup (for pysnap contributors)

```bash
git clone https://github.com/yourusername/pysnap.git
cd pysnap
pip install -e ".[dev]"
pytest tests/ -v --cov=pysnap
ruff check .
ruff format --check .
```
