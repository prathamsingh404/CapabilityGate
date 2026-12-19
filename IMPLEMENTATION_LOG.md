# Engineering checkpoints

## Checkpoint CG-000 — Scope and research (partial)

§§1–11,35–38,46. Reviewed both briefs, git ls-remote origin (empty), Get-CimInstance, uv python find 3.12, node -v and java -version. Saved master and brief. Verified initial primary links in docs/adr/001-scope.md. No executable runtime yet. Extended research tracked separately under research/. Restrict the core to isolated trusted fixtures. Next implement phase 3.

## Checkpoint CG-003

### Objective and implementation
Lock local runtime and test dependencies and add cross-platform CI

### Requirements and research consulted
Phase 003 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
.gitattributes, .github/workflows/tests.yml, pyproject.toml, scripts/check.ps1, src/capabilitygate/__init__.py, tests/test_install.py, uv.lock

### Tests executed
uv run pytest -q

### Observed results
.                                                                        [100%]
1 passed in 0.56s

### Security review and unresolved issues
Remote CI pending

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Implement scoped principals

## Checkpoint CG-004a

### Objective and implementation
Authenticate opaque expiring sessions and separate tenant roles

### Requirements and research consulted
Phase 004a in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
src/capabilitygate/storage.py, tests/test_identity.py, tests/test_install.py

### Tests executed
uv run pytest -q

### Observed results
..                                                                       [100%]
2 passed in 3.82s

### Security review and unresolved issues
Trusted local bootstrap and clock

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Bound delegated authority

## Checkpoint CG-004b

### Objective and implementation
Limit scoped grants and check every delegated ancestor

### Requirements and research consulted
Phase 004b in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
src/capabilitygate/grants.py, tests/test_grants.py

### Tests executed
uv run pytest -q

### Observed results
....                                                                     [100%]
4 passed in 1.48s

### Security review and unresolved issues
Three delegation edges at most

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Implement pure policy evaluator

## Checkpoint CG-005

### Objective and implementation
Version and validate restrictive policies separately from dispatch

### Requirements and research consulted
Phase 005 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
policies/demo.json, policies/tight.json, src/capabilitygate/grants.py, src/capabilitygate/policy.py, tests/test_grants.py, tests/test_policy.py

### Tests executed
uv run pytest -q

### Observed results
.....                                                                    [100%]
5 passed in 1.49s

### Security review and unresolved issues
Only fixed grammar supported

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Exercise real synthetic operations

## Checkpoint CG-006

### Objective and implementation
Serialize dispatch, usage and receipts across eight synthetic operations

### Requirements and research consulted
Phase 006 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
src/capabilitygate/__init__.py, src/capabilitygate/adapters.py, src/capabilitygate/gate.py, src/capabilitygate/grants.py, tests/conftest.py, tests/test_slice.py

### Tests executed
uv run pytest -q

### Observed results
...............                                                          [100%]
15 passed in 2.24s

### Security review and unresolved issues
Private trusted storage only and no arbitrary networking

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Propagate context labels

## Checkpoint CG-007

### Objective and implementation
Join actor and task sensitivity and record lineage for successful calls

### Requirements and research consulted
Phase 007 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
src/capabilitygate/flow.py, src/capabilitygate/gate.py, tests/conftest.py, tests/test_flow.py

### Tests executed
uv run pytest -q

### Observed results
................                                                         [100%]
16 passed in 2.24s

### Security review and unresolved issues
Fixed test helper task mismatch. Context overtaint remains possible

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Bind and consume one-time approvals

## Checkpoint CG-008

### Objective and implementation
Bind consent to canonical action, source version and context under writer lock

### Requirements and research consulted
Phase 008 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
formal/ApprovalLifecycle.cfg, formal/ApprovalLifecycle.tla, formal/CapabilityLifecycle.cfg, formal/CapabilityLifecycle.tla, formal/check.py, src/capabilitygate/approvals.py, src/capabilitygate/gate.py, tests/test_approval.py

### Tests executed
uv run pytest -q

### Observed results
..................                                                       [100%]
18 passed in 2.16s

### Security review and unresolved issues
Redacted arguments require an independent review channel

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Verify journal and sign portable evidence

## Checkpoint CG-009

### Objective and implementation
Verify journal linkage and export Ed25519 signed decision and outcome evidence

### Requirements and research consulted
Phase 009 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
src/capabilitygate/audit.py, src/capabilitygate/gate.py, tests/test_audit.py

### Tests executed
uv run pytest -q

### Observed results
...................                                                      [100%]
19 passed in 2.86s

### Security review and unresolved issues
External retention of trusted checkpoints required

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Confirm stdio MCP interoperability

## Checkpoint CG-010

### Objective and implementation
Return typed structured MCP results and verify stdio subprocess

### Requirements and research consulted
Phase 010 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
src/capabilitygate/mcp_server.py, tests/test_mcp.py

### Tests executed
uv run pytest -q

### Observed results
....................                                                     [100%]
20 passed in 6.15s

### Security review and unresolved issues
Plain dict failed structured output check, fixed with Decision. Discovery snapshot at launch

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Build replay

## Checkpoint CG-011

### Objective and implementation
Compare immutable action histories with fixed or simulated budgets and export deltas

### Requirements and research consulted
Phase 011 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
src/capabilitygate/gate.py, src/capabilitygate/mcp_server.py, src/capabilitygate/replay.py, tests/test_replay.py

### Tests executed
uv run pytest -q tests formal/test_refinement.py

### Observed results
........................                                                 [100%]
24 passed in 6.96s

### Security review and unresolved issues
Simulation freezes provenance and actions. Changed policy digest voids consent

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Validate lifecycle and prepare measurements

## Checkpoint CG-013

### Objective and implementation
Measure SQLite dispatch, concurrent agents and deny-all replay with raw timings

### Requirements and research consulted
Phase 013 in MASTER_SPEC §35. See research inventories and docs/adr for source scope.

### Files changed
pyproject.toml, src/capabilitygate/benchmark.py, src/capabilitygate/replay.py, tests/test_perf.py, uv.lock

### Tests executed
uv run pytest -q tests/test_perf.py

### Observed results
.                                                                        [100%]
1 passed in 1.27s

### Security review and unresolved issues
Single-machine descriptive sample

### Status
PASS for listed checks only. See REQUIREMENTS_MATRIX for phase coverage.

### Next action
Profile and verify measurements

## Checkpoints CG-012 through CG-020

Checkpoints for focused investigations are kept with the files they verify. The commits include overlapping work by separate contributors. In particular 7826b41 also introduced the initial models and 7b74ca2 included initial AgentDojo files. Later commits supplied their execution evidence.

| Phase | Objective, files and source evidence | Executed checks and observed status | Remaining risk and next step |
| --- | --- | --- | --- |
| 12 | §22 formal/README.md and formal/results.json | TLC checked 2,984 and 164 distinct states. Three refinement tests pass | Bounded only. Expand schedules |
| 13–15 | §§27–32 benchmarks/synthetic/README.md and benchmarks/agentdojo/README.md | Synthetic verify.py reconciled 2,880 rows. AgentDojo check_results.py checked 63 trials | Partial. B8 missing and fixed plans use oracle knowledge |
| 16 | §33 src/capabilitygate/benchmark.py and scripts/profile_runtime.py | cg benchmark, 1,000 sequential samples and 50 concurrent principals. Profiled 100 reviewed reads | WAL regressed sequential results. Retest connection reuse |
| 17 | §25 examples/agentledger/README.md | Eight tests with actual sibling project | One scoped provider. Expand provider recovery cases |
| 18 | §§23–26 dashboard/README.md and scripts/smoke.py | Two UI tests, eleven browser pages and live SDK calls passed | Manual refresh, no remote identity federation |
| 19 | §§39–42 reports/research_report.md and docs/reproducibility.md | uv run python scripts/generate_report.py --check passed | Compare independent baselines |
| 20 | §§43–46 reports/independent_review.md and reports/final_audit.md | Fresh environment 45 passed, zero skips. Four Python mutations detected. Two replay defects fixed | Partial. Container unverified. Read KNOWN_ISSUES before expanding deployment |

The narrow gate checks passed. The remaining research, deployment and third-party review limits are explicit. Critical findings were addressed before delivery. Full commands and reproduction paths are in the documents above.
