# Contributing to `nexnum`

Thank you for contributing to the official NexNum Python SDK.

## Development Setup

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\Activate.ps1 on Windows
pip install -e ".[dev]"
```

## Checks Before Opening a Pull Request

```bash
ruff check src tests examples
mypy src/nexnum
pytest
```

## Commit Style

Use Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
Never commit API keys, webhook secrets, or real phone numbers.
