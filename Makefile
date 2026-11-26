format:
	uv run ruff check --fix && uv run ruff format

test:
	uv run pytest tests -v
