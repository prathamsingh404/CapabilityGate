setup:
	uv sync --locked --python 3.12
test:
	uv run pytest tests formal/test_refinement.py benchmarks/synthetic
demo:
	uv run cg demo
check:
	uv run python scripts/smoke.py
benchmark:
	uv run cg benchmark
dashboard:
	npm --prefix dashboard ci --ignore-scripts
	npm --prefix dashboard run build
