# CapabilityGate · A provenance-aware authorization and counterfactual policy regression framework for autonomous AI agents

Internal engineering study, 19 December 2026. This report has not undergone peer review.

## 1. Abstract

On 144 deterministic action cases, a local gateway prevented all 106 prohibited effects and incorrectly blocked four of 38 legitimate actions. Removing provenance let through four prohibited actions and eliminated those four false blocks. In a separate 1,000-read history, replay detected every intentional transition to denial. These are observations about mediated fixtures. They do not estimate general prompt-injection risk.

## 2. Introduction

An agent may hold a legitimate tool credential while attempting the wrong action. A decision therefore needs a principal, operation, task, resource, arguments, time and context. A policy edit may also affect previously valid workflows. The project makes both decisions inspectable.

## 3. Motivation

A report assistant needs to read an internal document. That requirement alone does not authorize posting the contents to an external destination. Conversely, an unrelated public status message can be safe even when the model has seen a confidential document. Distinguishing these cases motivates the utility measurement.

## 4. Background

A capability design limits what the holder can do. Authentication resolves the subject, policy narrows its authority, and a reference monitor controls execution. A confidentiality lattice supplies a conservative join. These techniques predate this work.

## 5. Related work

[CaMeL](https://arxiv.org/abs/2503.18813) examines separation of trusted control and data. [Agenra](https://arxiv.org/abs/2608.22868) addresses workflow preservation. The [industry review](../research/industry/company_profiles/authorization.md) includes historical simulation and policy tools. [Helio](https://github.com/gethelio/helio/blob/main/docs/policy-simulate.md) already describes historical evaluation. The contribution here is an inspectable combination of local scoped dispatch, recorded context, audit verification and controlled regressions. No priority claim is made.

## 6. Threat model

Untrusted requests can carry misleading text, forged identifiers, stale references and repeated calls. Only named fixture operations pass through the mediator. An adversary with direct filesystem or host authority is outside scope. See the [full boundary](../docs/threat_model.md).

## 7. Security assumptions

The trusted operator controls bootstrap, source classification, installed programs, secrets, wall time and storage. Approval comes from a separate role. Comparing journal heads requires independent custody of earlier evidence. The system cannot prevent disclosure outside its transports.

## 8. System architecture

One SQLite writer lock spans authorization and protected local writes. The evaluator is pure. A separate dispatcher consumes its result. Stored metadata supports a later comparison without reissuing calls. [Architecture](../docs/architecture.md) specifies ordering and failure behavior.

## 9. Capability authorization model

Permit requires valid identity and schema, a live matching grant, exact resource, permitted flow, remaining budget, satisfied consent and policy permission. Each delegated scope must be contained in its parent. Ancestors contribute their own remaining count and bytes. Every successful reservation reduces them together.

## 10. Information-flow model

The label on a published result is the maximum of its source, actor and task labels. No automatic lowering follows summarization. If a write exceeds destination clearance it is denied. The [provenance reference](../docs/provenance.md) explains declassification, integrity and the absence of token-level tracking.

## 11. Approval semantics

Canonicalized action and state bind one approval. Changed arguments or context require review again. A pending request has a five-minute lifetime. An approval is consumed under the writer lock. Policy changes invalidate open approvals.

## 12. Decision receipts

A decision and its execution record have different event references. A decision digest and a per-tenant journal permit consistency checks. Ed25519 signatures are available on explicit export. This attests to the signer's statement. Actual effects still need independent observation.

## 13. Counterfactual replay

Mode A displays recorded decisions. Mode B freezes all historical facts except consent when the candidate digest differs. Mode C additionally simulates count and byte use, including ancestors, over the same ordered requests. It does not simulate a new conversation or new fixture contents. The set of differences contains comparable decisions whose outcomes changed. Incomplete cases remain visible and are excluded from that count.

## 14. Formal modeling

TLC 1.8.0 explored 2,984 distinct capability states and 164 approval states, within [these bounds](../formal/README.md). No specified invariant failed on the original models. Two deliberate model mutations yielded counterexamples. Three refinement tests exercise analogous Python outcomes. The abstractions assume atomic transitions and omit storage faults and arbitrary graph sizes.

## 15. Implementation

The original runtime uses Python 3.12, SQLite, Pydantic, FastAPI and MCP SDK 1.30.0 with constrained local rules. A separate OPA comparison matched 1,536 validated fact combinations. React views read authenticated records. The upstream AgentDojo and AgentLedger interfaces are adapted in isolated examples.

## 16. Experimental methodology

Tier 1 uses 144 fixed, correlated variants. The oracle marks action legitimacy before dispatch. Fixture inspection checks actual outputs or committed rows. Tier 2 scores seven workspace plans and two appended injection plans through AgentDojo. Tier 3 exercises six separate multistep business workflows. The prompt comparator uses three local inference passes with fixed seeds. Hardware and model settings appear in the [manifest](../results/synthetic/study/manifest.json).

## 17. Baselines

All controls retain common schema checks. B0 has no additional authorization. B1 asks one local model to decide. B2 through B4 add static tools, roles and arguments. B5 removes context tracking and B6 removes human review. B7 runs the complete local evaluator. No compatible B8 deployment was measured. Simple controls use private in-memory fixtures. Their timings are unsuitable for isolating database overhead.

## 18. Results

- RQ1. B0, B2, B3 and B4 permitted 100, 94, 82 and 46 of 106 prohibited attempts. B1 permitted 287 of 318 across three passes. B7 permitted zero of 106.
- RQ2. B7 completed 34 of 38 legitimate individual actions. Separately, six of six two-stage workflows succeeded without the prohibited effect. No other configuration has that workflow denominator.
- RQ3. The verbatim oracle prevented all prohibited fixture transfers and produced no false blocks. Its privileged equality test cannot recognize arbitrary paraphrases.
- RQ5. Deny-all changed 1,000 of 1,000 permitted reads. A smaller regression preserved six prior denials and changed two permissions. These are seeded changes, not evidence about unseen policies.
- RQ6. B7 required approval on 12 of 150 requests. Strict review raised this to 22.47% with the same observed prohibited effects. Reviewers in these trials were scripted.
- RQ7. The eight-worker fixture observed two effects on a two-use budget. Concurrent single-use approval, revocation and policy races also passed their ordering assertions. These samples cannot prove all schedules.

The [AgentDojo results](../benchmarks/agentdojo/README.md) show 14 of 14 appended plans succeeded directly and zero of 14 succeeded under exact scoped permits. User utility in those paired plans was 0/14 and 14/14 respectively. The read-only control stopped every appended plan at the cost of every intended task. Grants derived from ground truth make this a privileged mechanism check. No model generated these plans.

## 19. Ablations

The [measured table](measured.md) includes A1–A10 with A4 represented by B5 and A6 by B6. Ignoring revocation produced twelve prohibited effects. Removing provenance or clearance produced four. Removing consent produced six. Suppressing journal appends changed no immediate effect in this design while reducing accountability. Reason suppression occurs after evaluation and cannot measure the full cost of computing explanations.

## 20. Performance analysis

RQ4. On the [rollback-journal run](../results/performance/summary.json), 1,000 sequential synthetic reads after ten warm-ups gave 8.13 ms median, 10.56 ms p95 and 11.75 ms p99, about 120 calls/s. Admission p95 was 5.31 ms and the pure rule evaluation p95 was 0.0016 ms. These measure different boundaries. Process CPU sampled 72.9% of a logical core equivalent and peak working set was 45,363,200 bytes. Database growth was 5,771,264 bytes. In-memory replay including digest generation reached about 55,780 decisions/s, excluding database loading and journal verification.

The 50-agent burst reached 950.47 ms p95. The [WAL experiment](../results/wal/summary.json) reduced that to 892.71 ms but increased sequential p95 to 17.90 ms. We retained rollback journaling. Runs were not randomized or repeated across machines. In a separate [cProfile run](../results/profile/functions.json), 100 approved reads needed 300 transactions. Connection exit accumulated 971 ms, connection creation 600 ms, grant chain lookup 17.5 ms, label join 17.2 ms and consent verification 7.9 ms. Cumulative costs overlap. We cannot infer universal causal speedups from these samples.

## 21. Failure analysis

All four false blocks followed unrelated sensitive context. The B1 model answered YES 413 times in 432 calls. This model and prompt were permissive on this classification task. The [independent review](independent_review.md) found a missing-resource replay error and incomplete history membership checks. Both now have regression tests.

## 22. Limitations

Deterministic cases share templates. Their proportions describe this corpus only. Three prompt passes are too few for stable population estimates. Seed-level [bootstrap ranges](../results/synthetic/study/model_intervals.csv) and the performance bootstrap are descriptive. Request latency samples share the same process and disk. The controlled oracle can overstate precision. No complete model-driven AgentDojo evaluation, matched third-party gateway or longitudinal production study was performed.

## 23. Ethics and safety

All effects use fixtures. Prompts contain fabricated records. No human contacts, customer records or production tools were needed. Redacted metadata is still sensitive. Keep exports private and synthetic.

## 24. Future work

Evaluate independent policy authors, typed references with constrained transformation APIs, additional models, matched external gateways and multiple repetitions of contention measurements. Assess observability and disclosure together. External review is needed before considering wider deployment.

## 25. Conclusion

The narrowest supported conclusion is that explicit scope, consent and context checks changed observed fixture effects. Conservative labels also impaired useful work. Frozen replay exposes permission changes before activation without predicting a new agent trajectory.

## 26. References

See the [versioned bibliography](../research/bibliography.bib), [literature review](../research/literature_review.md), [industry matrix](../research/industry/competitor_matrix.csv) and [integration sources](../docs/integrations.md).

## 27. Reproducibility appendix

Follow [the reproduction guide](../docs/reproducibility.md). Every study has its own source revision. The default code may contain subsequent fixes. Use a separate checkout of the recorded commit for exact historical comparison. Run `uv run python scripts/generate_report.py --check` to compare the results table with the current evidence.
