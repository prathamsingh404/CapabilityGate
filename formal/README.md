# Bounded lifecycle checks

## Checkpoint CG-012

**Objective and requirements.** Section 22 asks whether lifecycle rules survive interleavings. Sections 11 and 34 ask how that abstraction connects to the implementation.

**Files and sources.** The TLA+ modules and matching cfg files in this directory define the models. The [TLA+ 1.8.0 release](https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0) supplies TLC. Consult the [tool notes](https://github.com/tlaplus/tlaplus/blob/master/general/docs/current-tools.md) for limitations. The checked-in Python harness checks the jar digest before launch. Java 8 failed on class version 55, so these results use a locally unpacked Temurin 17 JRE.

**Implementation.** Two independent, finite transition systems use atomic check-and-dispatch, matching the intended SQLite writer lock. Three workers each make one attempt in arbitrary order, with stuttering allowed throughout. A terminated request cannot be retried by the same worker.

* CapabilityLifecycle has tenant 1 and a foreign tenant, a root with two resources and two calls, one nonempty child subset with one call, and a third out-of-scope identifier. Expiration and revocation can end either grant between any two actions. A terminal parent disables the child even if its own phase remains live. NoExpansion and Isolated check subset and resource/tenant membership. Accounting checks both budgets and unique workers. Safety checks live ancestors at dispatch and irreversibility of terminal phases. This captures parts of INV-001 through INV-005, INV-012 and INV-019.
* ApprovalLifecycle has a single request, two distinct action identities, a reviewer, a requester, an administrative cancellation and one policy change. SingleUse, Bound, Current and Safety check exclusive consumption, action binding, policy invalidation and terminal stability. EventuallyClosed assumes weak fairness of expiration. An open approval will eventually close if expiration remains enabled and eventually runs. This says nothing about timely human intervention. It covers aspects of INV-007 and INV-018. Reviewer authorization is assumed by Resolve.

**Tests executed.** Run from the repository root. The recorded run used an explicit path via `--java`. The default uses Java on PATH.

```sh
curl -fLsS https://github.com/tlaplus/tlaplus/releases/download/v1.8.0/tla2tools.jar -o formal/tla2tools.jar
uv run python formal/check.py --output formal/results.json
uv run ruff check formal
uv run pytest -q formal/test_refinement.py
```

**Observed results.** TLC 2026.12.16.022133, rev 7c00e6c, one worker, fingerprint polynomial 0, seed 42. [Machine-readable evidence](results.json) includes model hashes, configurations, counts and mutation counterexamples. All three Python integration tests passed.

| System | Generated | Distinct | Outcome |
|---|---:|---:|---|
| Capability | 34,809 | 2,984 | No violation |
| Approval | 777 | 164 | No violation |
| Capability without tenant predicate | 51 | 17 | Isolated violated |
| Approval without digest predicate | 57 | 25 | Bound violated |

Mutants run in temporary copies. Their counts end at the first counterexample. The first admits a foreign request, the second allows an unrelated action.

**Security review and unresolved issues.** The model excludes byte sizes, clock arithmetic, multi-level delegation, principals beyond role guards, file IO, revocation of reviewer credentials, network faults, crashes, retries and provenance. Time is a nondeterministic event. The runtime checks expiration on access, so idle approvals may stay stored past expiry. TLA+ fairness abstracts a future status check. TLC uses fingerprints and has a nonzero collision risk. The concrete tests exercise three-worker races, delegation, revocation, policy rotation and binding. They provide selected witnesses only.

**Status.** PASS within bounds. A useful next check would inject failures between durable reservation and any future external dispatch.
