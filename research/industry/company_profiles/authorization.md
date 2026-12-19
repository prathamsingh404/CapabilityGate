# Closest overlaps

## Helio and other local replay work

[Helio’s policy simulator](https://github.com/gethelio/helio/blob/main/docs/policy-simulate.md) documents historical evaluation against candidate policy, reports differences and includes CI usage. Its [harness](https://github.com/gethelio/helio/blob/main/packages/proxy/src/policy/simulate/harness.ts) describes a virtual clock and reconstructed cumulative state. The [fidelity module](https://github.com/gethelio/helio/blob/main/packages/proxy/src/policy/simulate/fidelity.ts) deals with gaps in the evidence. The command can apply retention and write a simulation record even though the inner replay logic is read-only. Separate a claim about tool effects from a claim about local storage mutation.

[BranchLab](https://github.com/jlov7/branchlab) describes local trace comparison and policy simulation. [agentperms](https://github.com/hasanmehmood/agentperms) describes replay against a canned suite. [AgentProvenance](https://github.com/ByteYellow/AgentProvenance) describes replaying recorded evidence offline. These three README-level observations plus the Helio inspection supplement the original 26-project survey. No competitor was executed. GitHub's public API quota ended during secondary tree inspection.

## Authorization in the call path

[ToolHive authorization](https://raw.githubusercontent.com/stacklok/toolhive/main/docs/authz.md) is an important implementation baseline. The proxy can evaluate an MCP action and arguments. The server may still expand one requested object into linked data or produce side effects through its own credentials. [Stacklok’s Okta example](https://docs.stacklok.com/toolhive/guides-k8s/okta) applies roles to tools, while its [observability guide](https://docs.stacklok.com/toolhive/concepts/observability) describes sanitized arguments. Test both what crosses the policy boundary and what the adapter actually changes.

[Arcade’s tool configuration](https://docs.arcade.dev/en/build/create-tools/tool-basics/create-tool-auth) maps a callable to provider scopes. A prior OAuth grant does not itself encode a task-specific recipient, a one-use approval or a particular message. For example, the tool may have permission to send email while the requested destination remains outside the user's brief.

[Ponte](https://ponte.ai/) is a close product overlap on delegated authority, action review, testing on real activity and tamper evidence. Specific guarantees for counterfactual histories, signatures and independently checkable proofs need direct evidence. The matrix marks those broad claims partial.

## Information flow and policy logs

[Invariant Guardrails](https://invariantlabs.ai/blog/guardrails) describes tool restrictions and data flow constraints. [Snyk’s acquisition announcement](https://snyk.io/news/snyk-acquires-invariant-labs-to-accelerate-agentic-ai-security-innovation/) provides ownership context. The open analyzer and product announcement may describe different releases. Require a declared source-to-sink test before assuming equivalent behavior across them.

[Cerbos audit logs](https://www.cerbos.dev/features-benefits-and-use-cases/audit-logs) and [OPA decision logs](https://www.openpolicyagent.org/docs/management-decision-logs) supply decision records. Historical reevaluation requires retaining every input relevant to a candidate rule. Sanitization may remove an essential input. A valid audit chain cannot recreate missing data.

## Adjacent systems

See [scope, evidence and source per organization](../startup_inventory.csv) for identity, enterprise security, sandboxing, durable workflows and additional products. Closings are distinguished from announced intent. [Delinea confirmed the StrongDM acquisition](https://delinea.com/news/delinea-acquires-strongdm-to-secure-ai-with-continuous-authorization?trk=article-ssr-frontend-pulse_little-text-block). [F5 announced intent to acquire Zenity](https://www.f5.com/company/news/press-releases/f5-to-acquire-ai-agent-security-leader-zenity). [SentinelOne’s filing](https://www.sec.gov/Archives/edgar/data/1583708/000158370826000020/s-20260131.htm) names Prompt Security. [Check Point’s filing](https://www.checkpoint.com/downloads/investor/6k-december-2-2025.pdf#page=35) reports the Lakera closing. Ownership was not exhaustively verified for every organization.
