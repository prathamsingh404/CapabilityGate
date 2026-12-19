# Reproducing the preview

Use Python 3.12, uv and a private working directory. The measured host was Windows 11 with AMD Ryzen 7 260 and 24,474,716 KiB of visible memory. The optional Ollama comparison used the installed NVIDIA RTX 5050 Laptop GPU. All routine checks below can reuse stored model answers without GPU access. Run commands from the checkout root.

## New environment

```sh
uv sync --locked --python 3.12
uv run cg doctor
uv run cg demo
uv run pytest -q -ra tests formal/test_refinement.py benchmarks/synthetic --cov=capabilitygate
uv run python scripts/smoke.py
uv run ruff check src tests scripts
uv run mypy src --ignore-missing-imports
uv run bandit -r src -ll
uv build --wheel
```

The smoke script creates a temporary tenant, issues a grant through the CLI, starts a loopback server on a free port, uses both SDKs, revokes the grant, verifies denial, inspects the journal, exports comparison files and runs a small benchmark. Assertions must be enabled. On Windows set `$env:UV_PROJECT_ENVIRONMENT='.venv-check'` before sync to test a separate install.

## Reconcile saved evidence

```sh
uv run python research/verify_inventory.py
uv run python benchmarks/synthetic/verify.py results/synthetic/study results/synthetic/prompt.jsonl
uv run python benchmarks/agentdojo/check_results.py benchmarks/agentdojo/results.json
uv run python scripts/generate_report.py --check
```

The research script optionally accepts `--online`. It checks bibliographic identity only. The study scripts check stored outcomes and agreement with scorer logic. They do not perform model inference.

## Generate new results

Choose unused output directories. The default performance measurement includes the full local transaction. The replay throughput metric begins after SQLite loading. Do not compare the B0 in-memory baseline directly to disk-backed latency.

```sh
uv run cg benchmark --out .local/perf
uv run cg report --directory .local/perf
uv run python scripts/profile_runtime.py .local/profile
uv run python benchmarks/synthetic/run.py .local/study --answers results/synthetic/prompt.jsonl --jobs 3
uv run python benchmarks/synthetic/summarize.py .local/study
uv run python benchmarks/synthetic/verify.py .local/study results/synthetic/prompt.jsonl
```

For regenerated local inference, first follow [model prerequisites](../benchmarks/synthetic/README.md). For TLC, follow [formal setup](../formal/README.md). For a separate AgentDojo environment use its [nested lock](../benchmarks/agentdojo/README.md). For recovery, follow [the pinned AgentLedger example](../examples/agentledger/README.md). For browser checks follow [the console guide](../dashboard/README.md).

## Evidence versions

Use each experiment's manifest for the git revision, parameters and runtime versions. The WAL experiment intentionally changed storage configuration and was subsequently reverted. Later versions add OPA comparison support, stricter history verification, an updated cryptography lock and additional tests. The bounded model results and research inventories have separate provenance. Changes in elapsed times, random identifiers and timestamps are expected. To regenerate the compact checked-in table from its current inputs, run `uv run python scripts/generate_report.py` without `--check`.

## Expected failure cases

Agent sessions cannot list administrative state. Unknown or mismatched grants must yield a non-executing decision. Tainted sends to destinations without sufficient clearance must fail even if approval is offered. The two model mutation checks should find violations. A corrupted journal should prevent verified history export. Treat a client timeout as uncertain and consult receipts.
