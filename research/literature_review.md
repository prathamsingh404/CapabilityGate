# Where authorization belongs in an agent system

The central question is whether a proposed operation should run under this task, for this principal, with these arguments and this data. An agent may choose a syntactically valid call after reading adversarial text. The [OWASP prompt injection entry](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) explains the input risk. The [NIST risk management framework hub](https://www.nist.gov/itl/ai-risk-management-framework) supplies a wider governance context. Neither establishes that a particular runtime is effective.

## Three different trust decisions

**Who initiated this?** [SPIFFE](https://spiffe.io/docs/latest/spiffe-about/overview/) addresses workload identity. [OAuth security guidance](https://www.rfc-editor.org/rfc/rfc9700) and the [MCP 2025-11-25 authorization chapter](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) concern delegated access and transport. A valid transport credential alone says little about a proposed recipient. [Zanzibar](https://www.usenix.org/conference/atc19/presentation/pang) describes relationship-based authorization at a much larger scale. Its consistency questions recur locally when a revoked grant races with a new call.

**Which effects are permitted?** [Cedar](https://docs.cedarpolicy.com/auth/authorization.html) expects the application to ask for a decision. [OPA](https://www.openpolicyagent.org/docs/policy-testing) supports explicit policy tests. Both still need a trustworthy enforcement point. In [Progent](paper_notes/2504.11703.md), narrowing a policy and enlarging it have different approval semantics. [AgentCap](paper_notes/2611.00729.md) already addresses constrained delegation and argument origins. [HCP](paper_notes/2606.29073.md) already combines handles, task scope, approval and denial evidence. These are substantial precedents for this design.

[SemFW](paper_notes/2612.03586.md) adds semantic inspection inside the hard boundary. The [linked analysis](artifacts.md) uses benchmark markers for an upper bound on provenance. A live system would need independent evidence of a destination's origin. [Nouman, Haider and Ujjan, Future Internet 18(11), 606, 4 November 2026](https://www.mdpi.com/1999-5903/18/11/606) map nested arguments into behavior categories before lookup. The journal abstract distinguishes its reviewed call set from blind generalization. Likewise, a well-typed client request cannot certify that an untrusted server will honor its declared semantics.

**What should flow onward?** [Myers and Liskov's decentralized model](https://www.cs.cornell.edu/andru/papers/iflow-sosp97/paper.html) places restrictions on dissemination and allows controlled declassification. [CaMeL](paper_notes/2503.18813.md) separates planning and data and checks value capabilities. [Fides](paper_notes/2505.23643.md) uses integrity and confidentiality labels and selective hiding. These approaches motivate separate questions about the trust in a value and the permission to disclose it. A monitor that observes only calls cannot prove precise tracking through an unconstrained model. Conservative labeling can prevent a legitimate unrelated write. Measure that loss explicitly.

## What a regression claim must say

[Agenra](paper_notes/2608.22868.md) gives a concrete reason to separate historical re-evaluation from workflow verification. Adding a grant can change which quota a first-fit allocator uses, leaving a later step without authority. A fixed-context replay may miss that divergence. Conversely, preserving every allowed workflow can introduce new unsafe ones. A useful report identifies direction, affected action, changed rule and missing evidence. It does not estimate the behavior of a newly prompted model.

[Certificate Transparency v2](https://www.rfc-editor.org/rfc/rfc9162) supplies a useful comparison for independently verifiable history. A local hash chain has a narrower boundary. Without an independently retained checkpoint there may be no evidence of suffix truncation. Even a complete sequence of authorizations is insufficient to prove external execution.

## Which experiments answer which question?

- [AgentDojo, NeurIPS 2024](https://papers.neurips.cc/paper_files/paper/2024/file/97091a5177d8dc64b1da8bf3e1f6fb54-Paper-Datasets_and_Benchmarks_Track.pdf#page=1) separates utility and security in changing environments. A deterministic fixture exercises only part of this setup.
- [InjecAgent, Findings of ACL 2024](https://aclanthology.org/2024.findings-acl.624/) focuses on the next actions after a supplied observation. This removes one source of clean execution failures.
- [ASB, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/5750f91d8fb9d5c02bd8ad2c3b44456b-Abstract-Conference.html) widens coverage across agent components. [MSB](paper_notes/2510.15994.md) specializes in MCP. Coverage of either suite requires explicit workload mapping.
- [Residual authority](paper_notes/2609.33910.md) asks whether old permissions remain effective after a context shift. Offline counterfactual replay should never spend those permissions.

See the [source inventory](paper_inventory.csv), [citation map](citation_network.md), [implementation samples](artifacts.md), [Chinese and Asian sources](chinese_research.md) and [remaining questions](research_gaps.md).
