# Defensible engineering scope

The [literature](literature_review.md) and [implementation samples](artifacts.md) show substantial overlap with the requested project. [HCP](paper_notes/2606.29073.md) already combines scoped execution with data transfer checks. [AgentCap](paper_notes/2611.00729.md) already covers provenance and delegation. [Agenra](paper_notes/2608.22868.md) already studies policy revisions and replay. We make no priority claim.

A narrower goal is to let an engineer inspect the evidence for a local tool decision and evaluate a changed policy on that same evidence without invoking the tool. The practical question is how to detect a newly permitted action and distinguish it from a newly blocked legitimate task.

| Open question | Useful experiment | What would remain unproven |
| --- | --- | --- |
| Are recorded facts sufficient? | Replay the original policy and count mismatches and unavailable fields separately. | Correctness of the original labels. |
| Does a revision permit a harmful transfer? | Hold task, caller, resource, observed history and approval evidence fixed. Review every deny-to-allow transition against an independent label. | The future requests a changed agent would generate. |
| Does conservative tracking impede normal work? | Pair confidential-read cases with unrelated permitted writes. Report lost utility alongside blocked transfers. | Generalization to other workloads. |
| Can policy updates change quota consumption? | Compare fixed decisions to a separate stateful execution with fresh synthetic budgets. | Universal preservation of workflows. |
| Is an approval still applicable at dispatch? | Mutate one fact at a time, expire or revoke the grant and race two consumers. | External provider atomicity. |

These are test designs, not claims about measured results. Consult the runtime results and known issues before relying on an individual property.
