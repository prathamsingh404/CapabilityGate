# What remains worth testing

[Prior art](company_profiles/authorization.md) includes policy simulation over historical gateway traffic, signed evidence claims, data flow constraints and developer-facing agent evaluations. A combination of feature names cannot establish novelty.

A defensible contribution is a reproducible experiment where an operator can inspect exactly which inputs were retained, which rule changed and whether a synthetic destination observed an effect. Three examples distinguish useful evidence from a count of policy transitions.

1. A later send depends on a prior sensitive read. If the candidate would deny that read, evaluating the historical send against its old labels answers a conditional question. The new trajectory may never reach the send.
2. A candidate narrows recipients. The old receipt has only a payload digest. The system must identify which metadata supports comparison and flag rules outside that evidence.
3. A decision was approved before revocation. Test the dispatch boundary after revocation and preserve the earlier approval for investigators.

These are test designs. The implementation matrix and results must establish which can be demonstrated. No comparative performance or superiority claim follows from this source review.
