# Contributing to pysnap

Thanks for wanting to contribute! Here's how.

## Development Setup

```bash
git clone https://github.com/thewizard2030/pysnap.git
cd pysnap
pip install -e ".[dev]"
pytest
```

## Adding a New Framework Template

1. Create `pysnap/templates/<framework>/template.json` with the file mapping
2. Add `.j2` template files for every entry in the manifest
3. Add the framework to `SUPPORTED_FRAMEWORKS` in `pysnap/config.py`
4. Add tests in `tests/test_create.py` (add to `FRAMEWORK_DB_COMBOS`)
5. Run `pytest` -- all generated `.py` files must pass `py_compile`

## Adding a Community Plugin

Plugins use Python entry points. See [plugins.py](pysnap/plugins.py) for the full contract.

```toml
# In your plugin's pyproject.toml
[project.entry-points."pysnap.plugins"]
my-template = "my_package.plugin:register"
```

## Code Style

- Ruff for linting and formatting (`ruff check .`)
- Type hints on all public functions
- Line length: 100

## Pull Request Process

1. Open an issue first for significant changes
2. Fork the repo and create a feature branch
3. Write tests for new functionality
4. Ensure `pytest` passes (59+ tests)
5. Submit the PR with a clear description

## Reporting Bugs

Open a GitHub issue with:

- `pysnap --version` output
- Python version
- OS
- Steps to reproduce
- Expected vs actual behavior
