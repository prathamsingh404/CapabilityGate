# CapabilityGate project state

## Current phase

Phase 20 research preview. All phases have an implementation, experiment or scoped assessment. See REQUIREMENTS_MATRIX.md for partial coverage. GitHub Actions status belongs to the pushed commit.

## Confirmed requirements and completed components

The original briefs, trust boundary, local identity and authority path, eight operations, policy and OPA comparison, flow, consent, audit, MCP, replay, SDK, console, formal models and research evidence are present. The README is the entry point.

## Tests and unresolved checks

A separate environment passed 45 core, formal refinement and synthetic tests together. Eight AgentLedger integration tests passed separately. Two console tests and browser checks passed. One Starlette deprecation warning remains. Docker was unavailable and Ubuntu WSL failed to attach its disk. No external certification or production provider was attempted.

## Decisions and research

See docs/adr and research/README.md. Prior systems already offer simulation and overlapping controls. The default uses the rollback journal after an unfavorable sequential WAL result. Mode C only simulates budgets.

## Security and evidence

All 20 invariant rows point to checks and limits. Results live in results/synthetic/study, results/performance, results/wal, results/profile, benchmarks/agentdojo and formal. The default runtime prevented 106 prohibited actions and blocked four legitimate ones in the controlled corpus. See reports/final_audit.md for scope.

## Next five engineering tasks

1. Test precise typed references on transformations outside the verbatim oracle.
2. Repeat contention measurements with matched connection lifecycles.
3. Design and qualify an independent policy source for AgentDojo.
4. Compare a compatible third-party gateway on matched fixtures.
5. Add a tested container deployment boundary and external review before wider use.

## Files to reread

AGENTS.md, MASTER_SPEC.md, PROJECT_BRIEF.md, REQUIREMENTS_MATRIX.md, KNOWN_ISSUES.md, docs/threat_model.md, docs/security_invariants.md, docs/adr, reports/final_audit.md and current Git changes.

## Workflow dependency review

Pinned the workflow actions and disabled checkout credential persistence. Both synthetic approval tests passed locally with `python -m pytest -q tests/test_approval.py`. YAML parsing succeeded. The local check did not exercise package publication or the hosted dependency audit.

## Verifying the disposable smoke environment

Run `python scripts/smoke.py` in the project environment. The disposable CLI and loopback HTTP test passed revocation, audit and replay checks. The local tests directory passed 40 tests. The smoke test uses isolated fixtures and says nothing about external account permissions.
