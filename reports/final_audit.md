# Final assessment of the 0.1 research preview

Scope is the local synthetic system on Windows 11. This is an internal review. The [separate reviewer](independent_review.md) examined the core and independently rechecked two corrections. No external penetration test, production deployment or compliance review took place.

## Audit 1 · Research integrity

The inventory check reconciled 122 unique arXiv records with 25 selected notes and BibTeX entries. The reviewer checked title and author lists online. Abstract screening was machine-assisted. Paper review targeted sections of selected full texts. The [industry matrix](../research/industry/competitor_matrix.csv) covers 42 organizations and projects, with unknown cells retained. Product documentation is weaker evidence than execution. The [gap review](../research/research_gaps.md) identifies overlapping mechanisms. The project makes no novelty claim.

Both the published and fresh synthetic runs reconciled 2,880 rows, 432 model responses and six workflows. The fresh run reused recorded model answers. A comparison by configuration, unauthorized effect count, false blocks and request count showed no differences. The AgentDojo results verifier checked 63 plans. The [report generator](../scripts/generate_report.py) regenerated and verified the compact table. Manifests identify individual revisions, including the slower WAL trial. The synthetic model responses were collected before the harness commit. See the dedicated model provenance file. No missing external gateway result is imputed.

## Audit 2 · Security architecture

Review covered static operation binding, host-held credentials, tenant keys, exact scope, parent constraints, single-use consent, policy failure, flow and adapter access. The tests exercised revocation during dispatch, cross-tenant and wrong-principal requests, suspended ancestors, missing OPA, denied writes and rejection of arbitrary schemas. The subprocess MCP test and local HTTP client exercised transport paths. A denied request produced no adapter receipt. The synthetic scorer independently read the destination.

The first history verifier accepted extra decision rows lacking journal witnesses. The corrected reader checks both directions and obtains the trace in a single verified transaction. Another defect allowed mode C to present a missing resource as available after simulated budget changes. Both are covered by [regression tests](../tests/test_history.py). The [trusted host exclusions](../KNOWN_ISSUES.md) remain material.

## Audit 3 · Implementation correctness

A new uv environment ran `uv run --locked pytest -q -ra tests formal/test_refinement.py benchmarks/synthetic --cov=capabilitygate --cov-report=term-missing` with **45 passing tests, zero skips, 91% statement coverage** and one Starlette TestClient deprecation warning. The ordinary test directory accounts for 40, refinement for three and synthetic for two. Separate AgentLedger tests passed 8/8. Python mutation checks in isolated copies detected all four selected defects in resource, consent, flow and revocation checks. TLC produced the two expected mutation counterexamples. The [bounds](../formal/README.md) matter.

Ruff passed on src, tests and scripts. Mypy reported no issues in 17 source files under its default analysis with ignored missing imports. Untyped bodies are not exhaustively checked. Bandit at medium or higher severity produced no findings. Three local Semgrep rules scanned 17 files with no findings. pip-audit initially reported PYSEC-2026-3552 against cryptography 49.0.0. Updating core and nested locks to 51.0.1, then repeating the exported runtime audit produced no known findings. The dashboard npm audit was also clean. These checks have limited coverage.

Storage creates the initial schema on first use. There is no previous-version migration exercise. The operator controls the database and program path. Errors during dispatch use a savepoint. Errors acquiring storage or committing can surface to clients. Reconcile any uncertain effects manually.

## Audit 4 · Reproducibility

A separate `.venv-check` installed 59 packages from the lock using Python 3.12.11. A built wheel installed in a separate isolated environment and returned a valid demo audit. The CLI smoke script initially called report with a positional path. The corrected `--directory` option passed with a fresh tenant, separate worker, real HTTP requests, both SDKs, denial after revocation, journal verification, mode B exports, a 12-call benchmark with four agents and report readback.

We repeated the README example in PowerShell using disposable paths. A preview consumed no budget. The successful read charged one call and 16 bytes. The revoked grant yielded DENY and exit 3. Modes A, B and C exported reports. Both candidate comparisons changed three of the five demo decisions. See [the guide](../docs/reproducibility.md). Docker was unavailable on PATH. The Ubuntu WSL distribution failed to attach its disk. Container operation is unverified.

## Audit 5 · External developer usability

A reader can install, create identities, seed synthetic data, register a built-in, issue and revoke a scoped grant, review a policy, call both SDKs, inspect evidence, replay history and regenerate results with the README commands. The console built successfully, two model tests passed and a Chrome walkthrough exercised all eleven views, authentication failure, filtering, lineage, invalid policy handling, comparison, mobile layout and sign-out. No outside usability study was conducted.

## Release decision

Publish the source and scoped evidence as a research preview. Do not infer production readiness or full completion of the broader research agenda. The [matrix](../REQUIREMENTS_MATRIX.md) and [open issues](../KNOWN_ISSUES.md) separate supported behavior from deferred work. Remote CI is evaluated on the pushed revision, separately from these local observations.
