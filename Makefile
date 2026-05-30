.PHONY: run
run:
	PYTHON_GIL=0 uv run python -X gil=0 -m src.main

.PHONY: test
test:
	uv run pytest

.PHONY: test-cov
test-cov:
	uv run pytest --cov=src
