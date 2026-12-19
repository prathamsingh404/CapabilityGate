# Policy and grant reference

Every tool pins one operation. IDs start with an ASCII alphanumeric and contain at most 64 letters, digits, underscores or hyphens. Unknown fields fail validation. Tool names are enumerated separately. JSON parsers can resolve duplicate keys before validation. Use unambiguous documents.

| Field | Default | Meaning |
| --- | --- | --- |
| allow | [] | Eligible built-ins, still subject to grants |
| deny | [] | Exclusions overriding allow |
| blocked | [] | Resource names blocked across tools |
| approval | [] | Tools requiring a reviewer even if the grant does not |
| max_size | 4096 | Per-request payload bytes from 0 through 65536 |
| clearance | {} | Maximum sensitivity per destination ID. Unlisted targets accept public data only |

Fixed failures come first, followed by policy exclusions, size, flow and consent. An absent policy yields ERROR. An empty policy denies all. A replacement can remove a prior policy restriction but cannot enlarge a grant. Reads require empty text, writes nonempty text. Adapter outputs are limited to 4096 bytes. HTTP probes charge 12 payload bytes. Network envelopes do not count.

Activation stores normalized content, SHA-256, parent, time, principal, validation flag, test reference and active status. The suite field links to evaluator tests. Activation validates structure without running test files. Run `cg policy test policies/demo.json policies/tests.json` first. Rollback creates a fresh version and invalidates pending and approved actions even when content is identical.

## Grant example

```json
{"tool":"database.read","resources":["record"],"task":"report","max_calls":2,"max_bytes":128,"delegate":false,"approval":false}
```

`start` and `expires` are Unix seconds. Omitted or zero means issuance for start and one hour after issuance for expiry. The lower bound is inclusive, upper exclusive. Specify expiry no later than the parent's when delegating. Children may narrow resources, time and limits or add approval requirements. The tool and task are fixed. Three child edges are supported. Every dispatch charges all ancestors. Revoked or expired ancestors disable descendants. Terminal grants cannot be reactivated through the API.

## Optional OPA corroboration

A trusted host may set `gate.opa` to an absolute OPA executable path to require agreement with [the bundled Rego](../src/capabilitygate/gate.rego). Process startup occurs under the lock. Nonzero exit, disagreement, undefined output and the three-second timeout prevent execution. OPA receives validated facts without message bodies. Protect its binary and environment.

The [OPA 1.10.1 Windows amd64 release](https://github.com/open-policy-agent/opa/releases/tag/v1.10.1) matched its published SHA-256 `4c932053350eabca47681208924046fbf3ad9de922d6853fb12cddf59aef15ce`. Running `uv run python scripts/compare_opa.py .local/opa.exe` matched 1,536 outcomes for one policy over a finite grid. This comparison excludes identity and grant resolution.
