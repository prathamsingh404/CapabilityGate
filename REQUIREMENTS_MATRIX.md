# Requirements and evidence

The master document remains the specification. A pass below means observed within the stated scope. The five groups are logical work packages. Separate contributors overlapped research, model preparation, experimental scaffolding and tests. Git order is not a claim of strictly serialized phase completion.

## Phase inventory

| Phase | Scope and evidence | Status and gap |
| --- | --- | --- |
| 0 | [122 machine-assisted abstract screens](research/README.md), 25 notes, version checks | Partial. Section review rather than complete extraction for every paper |
| 1 | [Literature](research/literature_review.md), [industry](research/industry/README.md), 42 organizations, 26 discussions, 11 job descriptions | Partial. Source coverage and vendor status incomplete |
| 2 | [Boundary](docs/threat_model.md), [decisions](docs/adr/), [invariants](docs/security_invariants.md) | Pass for local model |
| 3 | uv.lock, pyproject, workflows, isolated package tests | Local checks pass. Remote status requires Actions verification |
| 4 | storage, grants and boundary tests | Pass for local roles, opaque sessions and three delegation edges |
| 5 | policy, gate, optional OPA comparison | Pass for bounded rules, no arbitrary Rego |
| 6 | [Eight built-ins](src/capabilitygate/adapters.py) and test_slice | Local effects only. No native-code sandbox |
| 7 | [Flow model](docs/provenance.md), test_flow | Coarse tracking. Handle oracle only |
| 8 | approvals, test_approval and test_boundaries | Separate roles. Redacted review and lazy expiry |
| 9 | audit, test_audit and test_history | Explicit signing, external anchor custody required |
| 10 | [MCP transports](docs/integrations.md) and test_mcp/test_transport | Partial. Single identity, no remote proxy, limited cancellation |
| 11 | replay, test_replay, test_history | A and B supported. C varies budgets only |
| 12 | [Models and results](formal/README.md) | Bounded safety and approval liveness checks, no proof of runtime |
| 13 | [Action cases and workflows](benchmarks/synthetic/) | 144 deterministic variants and six workflows |
| 14 | [63 AgentDojo trials](benchmarks/agentdojo/) | Partial. Privileged plans, selected tasks only |
| 15 | [B0–B7, A1–A10 and additional controls](reports/measured.md) | Partial. No B8, limited model and utility comparisons |
| 16 | [Performance](results/performance/), [WAL](results/wal/), [profile](results/profile/) | Single machine and substantial burst latency |
| 17 | [AgentLedger](examples/agentledger/README.md) | Eight tests on a single synthetic provider |
| 18 | [Dashboard](dashboard/README.md), [SDK and CLI](docs/integrations.md), scripts/smoke.py | Local preview. Manual refresh |
| 19 | [Report](reports/research_report.md), [reproduction](docs/reproducibility.md) | Empirical findings with explicit limits |
| 20 | [Independent internal review](reports/independent_review.md), [five audits](reports/final_audit.md) | Research preview only. No external assessment |

## Invariant evidence

All tests below live in tests/ unless a different path is named. Each row uses the matching ID in [§11](MASTER_SPEC.md). C and A denote the bounded CapabilityLifecycle and ApprovalLifecycle models, respectively. A dash indicates no model claim. Integration tests exercise the real SQLite path. Multiple rows may share a single parameterized test.

| ID | Implementation and test | Model | Boundary |
| --- | --- | --- | --- |
| INV-001 | gate.call, test_slice.test_tools, test_mcp.test_stdio | C | Trusted dispatcher |
| INV-002 | grants.chain, test_slice.test_failures | C | Missing reference |
| INV-003 | grants.chain, benchmarks/synthetic/test_trials.test_matrix | C | Trusted time |
| INV-004 | grants.revoke, test_boundaries.test_revocation_order | C | Admitted work may finish |
| INV-005 | grants.narrower, test_grants.test_narrow and test_delegate | C | Shared ancestor budgets |
| INV-006 | approvals.resolve, test_approval.test_approval | A | Distinct principal roles |
| INV-007 | gate and approvals.consent, test_approval.test_approval | A | Canonical action binding |
| INV-008 | flow, test_flow.test_join | — | Fixture data treated as opaque text |
| INV-009 | policy, test_opa.test_unavailable and test_slice.test_failures | — | Missing or failing evaluator |
| INV-010 | storage.tx, test_boundaries.test_tenant_and_subject and test_transport.test_transport | — | Session custody |
| INV-011 | policy.Action, test_slice.test_failures | — | Validated object schema |
| INV-012 | storage.Tx, test_boundaries.test_tenant_and_subject | C | Host trusted |
| INV-013 | gate.facts, test_slice.test_failures and test_trials.test_matrix | C | Distinct tool names |
| INV-014 | flow.join and policy.decide, test_flow.test_join, test_boundaries.test_join_order | — | Mediated context only |
| INV-015 | replay, test_replay.test_replay | — | No dispatch path |
| INV-016 | storage.event and audit.inspect, test_audit.test_receipt and test_history.test_no_orphans | — | External anchoring required |
| INV-017 | policy.activate, test_policy.test_policy | — | Local administrator |
| INV-018 | approvals.consent, test_approval.test_expiry | A | Resolution and use |
| INV-019 | gate, test_slice.test_race and formal/test_refinement.test_capability_accounting | C | Single SQLite database |
| INV-020 | policy.Tool and registry, test_slice.test_tools and test_failures | — | Statically registered fixtures |

## Sections beyond the phase list

§§1–9 and the companion brief inform the ADRs, inventory and module organization. The proposed directory tree and stack were adapted to a compact Python package. §§10–26 map to phases 2–12 and 17–18. §§27–34 map to the studies and assessment. §§35–38 are tracked in the state, log, research and issue files. §§39–46 map to the reports, README, contribution guide, [upstream drafts](docs/upstream.md) and release files. See [known limits](KNOWN_ISSUES.md) before interpreting any pass.
