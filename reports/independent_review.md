# Independent core review · 19 December 2026

A separate coding agent reviewed the runtime written by the main implementer. That reviewer also authored the literature inventory and the optional AgentLedger example, so those components do not have independent authorship and review here. This is an internal engineering review. It provides no external security certification.

## Two defects found and rechecked

| Finding on 64b61d3 | Impact and retest on 733b019 |
| --- | --- |
| A one-use database grant covered both a present and an absent resource. Reading the first used the budget. The second was recorded as BUDGET. When the candidate blocked the first, mode C incorrectly reported the second as permitted. | A misleading replay result. The live gate had denied the second call. After the fix the live reason was ABSENT, and replay returned POLICY and ABSENT with two denials. |
| In a temporary database, an extra decision row with no corresponding evidence event still passed a checkpoint-based audit. The original inspection checked references from the journal in only one direction. | A trusted-storage consistency gap. The same check now returned false. The revised history reader checks ordered membership and captures the verified records under one lock. No untrusted agent access to the database was assumed. |

Reproducible regressions live in [test_history.py](../tests/test_history.py). The new tests also cover an extra completion record and a legacy snapshot with the budget reason.

## Enforcement checks

I ran additional inline Python checks with `uv run --locked python -` against disposable SQLite fixtures. These are observations from individual runs.

- Two tenants each held a synthetic record with the same name. A credential from the second tenant received MISSING for a grant from the first.
- Six threads submitted sixteen calls alternating a parent and a delegated grant sharing a two-call budget. Two succeeded and the parent recorded two uses. At the exact expiration time the child received TIME.
- After one agent read a level-two record, another agent on the same task tried to write to a destination with default clearance. The result was FLOW.
- A configured but nonexistent OPA executable yielded ERROR and NOT_DISPATCHED. A disabled built-in yielded DISABLED. A policy activation attempt using an agent credential raised PermissionError and the audit recorded the authorization failure.

## Reproduction and evidence

| Command from the repository root | Observed |
| --- | --- |
| `uv run --locked pytest -q -ra` | 29 passes after the fixes, then 40 passes without skips with the boundary tests at 23e6311. One Starlette TestClient deprecation warning. |
| `uv run --isolated --locked --python 3.12 cg demo` | Two successful executions, two denials and one approval request. Audit valid. |
| `uv run --locked python benchmarks/synthetic/verify.py results/synthetic/study results/synthetic/prompt.jsonl` | 2,880 stored rows, 432 model responses and six workflows checked. This verifies saved evidence without rerunning inference. |
| `uv run --isolated --locked --python 3.12 --with ../AgentLedger python -m pytest examples/agentledger -q` | Eight passed using the [pinned sibling checkout](../examples/agentledger/README.md). |
| `uv run --no-project --python 3.12 python research/verify_inventory.py --online` | All 122 arXiv IDs matched titles and author lists. This establishes metadata correspondence only. |

## Residual limits

The built-in registry is defined in code. Its stored entries are enable and disable overrides. The default-enabled behavior for built-ins means an empty registry table does not imply a disabled tool set. Grants and policy checks still apply. The policy gates confidentiality, while the separate integrity field records provenance. It does not supply general integrity-based policy constraints.

Only mediated operations are covered. The trusted Python host can access adapter code and storage directly. The audit check depends on protecting that host and retaining external checkpoints. Approval review uses redacted facts and requires a trusted way to inspect the actual action. A transport deadline does not prove a worker thread stopped before committing. Reconcile uncertain results before any retry. Mode C preserves historical context and varies budgets, so its results do not describe a regenerated conversation. No claims about production providers, regulatory compliance or general agent safety follow from these tests.
