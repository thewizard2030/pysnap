# my-api

> Generated with [pysnap](https://github.com/yourusername/pysnap)

## Stack

- **Framework:** FastAPI
- **Database:** Sqlite
- **Package Manager:** uv
- **Auth:** JWT
- **Docker:** Yes
- **CI/CD:** GitHub Actions

## Getting Started

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Visit:
- **Docs:** http://localhost:8000/docs
- **Health:** http://localhost:8000/api/v1/health

## Tests

```bash
uv run pytest tests/ -v
```

## Docker

```bash
docker compose up --build
```
