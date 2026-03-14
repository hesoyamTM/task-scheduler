.PHONY: run
run:
	python3 -m src.main

.PHONY: test
test:
	uv run pytest

.PHONY: test-cov
test-cov:
	uv run pytest --cov=src
