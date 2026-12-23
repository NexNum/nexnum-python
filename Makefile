.PHONY: install test lint typecheck build clean

install:
	python -m pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check src tests examples

typecheck:
	mypy src/nexnum

build:
	python -m build

clean:
	rm -rf build dist .pytest_cache .mypy_cache .ruff_cache src/*.egg-info
