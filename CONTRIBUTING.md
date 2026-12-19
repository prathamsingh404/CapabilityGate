# Contributing

Use a feature branch with synthetic fixtures. Run `uv sync --locked --python 3.12`, then `uv run pytest tests formal/test_refinement.py benchmarks/synthetic`, `uv run ruff check src tests`, `uv run mypy src --ignore-missing-imports` and `uv run python scripts/smoke.py`. For console changes run the [browser checks](dashboard/README.md).

Describe the trust boundary, decision and effect before and after your change. Include a regression test that observes the underlying fixture, update the invariant matrix, and describe any change to the recorded snapshot format. Keep ablations outside the runtime. Add protocol tests for transport changes. Record failed comparisons and preserve raw results under a fresh experiment path. Never commit a token, local database, signed private material or real customer payload.

Contributions are accepted under Apache-2.0. Use [private reporting](SECURITY.md) for suspected vulnerabilities.
