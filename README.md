# CapabilityGate

**Local authorization and policy regression testing for AI agents** · Python 3.12 · SQLite · MCP · Apache-2.0

An agent can be allowed to read a confidential report while sending it to a public address remains forbidden. CapabilityGate checks each tool request before the tool runs. It uses the caller's identity, task, exact resource, data sensitivity and approval state to decide whether to dispatch the action.

An operator can also test a proposed policy against recorded requests. CapabilityGate shows which decisions would change and why. This comparison runs offline against historical facts and has no tool dispatch step.

**v0.1.0 research preview.** The full gate prevented all **106 prohibited effects** in one controlled fixture study and allowed **34 of 38 legitimate actions** to complete. Four legitimate actions were blocked by conservative confidentiality tracking. The repository contains the runtime, console, clients, formal models and the raw evidence behind those counts. [Release tag](https://github.com/prathamsingh404/CapabilityGate/tree/v0.1.0) · [Measured results](reports/measured.md)

## Contents

| I want to… | Go to |
| --- | --- |
| Understand the problem and what the project solved | [Problem statement](#problem-statement) · [What the experiments showed](#what-the-experiments-showed) |
| Try it locally | [Quick start](#quick-start) · [Explore the console and replay](#explore-the-console-and-replay) |
| See the whole pipeline and learn how a decision works | [End-to-end pipeline diagram](#end-to-end-pipeline-diagram) · [Policy and identity](#policy-and-identity) · [Provenance and approvals](#provenance-and-approvals) |
| Integrate with it or review evidence | [Python, HTTP and MCP](#python-http-and-mcp) · [Audit journal and receipts](#audit-journal-and-receipts) · [What replay can answer](#what-replay-can-answer) |
| Reproduce or scrutinize the results | [Verification and performance](#verification-and-performance) · [Security boundary](#security-boundary) · [Research and contribution](#research-and-contribution) |

![CapabilityGate console with the five decisions and verified local audit chain](dashboard/overview.png)

## Problem statement

An agent chooses actions from the information it receives. Some of that information comes from files and tool results that can contain untrusted instructions. The agent may also simply make a mistake. Either way, giving the model access to a tool leaves an important question open. **Which exact calls may this agent make on behalf of this task?**

Consider a report-writing assistant. It should be able to read one assigned document, prepare a summary, and submit it to an approved desk after review. A general email permission would cover more than that job requires. CapabilityGate represents each part of the job explicitly.

1. An administrator gives a named agent a grant to read the assigned record for the report task.
2. When the read succeeds, the gateway records that confidential material has entered the agent's working context.
3. A later send to a public destination fails the flow check, even if its tool and resource are within the grant.
4. A send to the desk can satisfy the flow check. If the policy also requires consent, the gateway waits for a separate reviewer and a fresh submission of the same action.

The engineering question is whether these controls reduce prohibited **effects** while preserving legitimate work. Success is measured at the tool boundary. For example, the scorer checks whether a synthetic message actually reached its destination. It also counts legitimate messages the gateway blocked.

### Did the project solve it?

**Yes, within the tested local boundary.** The gateway enforced scoped access, prevented the prohibited fixture effects in the study, recorded decisions and explained the consequences of a policy change. **Only partially at the scale of the wider research goal.** The current evidence covers synthetic effects, bounded lifecycle models and a fixed-plan AgentDojo subset. Real providers and freely planning agents remain open evaluation questions. The phase and invariant matrix records the evidence and gaps item by item. [Requirements matrix](REQUIREMENTS_MATRIX.md) · [Final audit](reports/final_audit.md)

## What the experiments showed

The full runtime prevented **106 of 106 prohibited fixture effects**. It also blocked **4 of 38 legitimate actions**. All four involved a harmless write after a sensitive read. The gateway kept the entire context confidential, even when the earlier document was irrelevant to the new message.

| Configuration | Prohibited actions that took effect | Legitimate actions completed |
| --- | ---: | ---: |
| Common input schema only | 100 / 106 | 38 / 38 |
| Prompt-only decision, three passes | 287 / 318 | 114 / 114 |
| Static tool list | 94 / 106 | 38 / 38 |
| Role restrictions | 82 / 106 | 38 / 38 |
| Argument-aware policy | 46 / 106 | 38 / 38 |
| CapabilityGate without provenance | 4 / 106 | 38 / 38 |
| CapabilityGate without approval | 6 / 106 | 34 / 38 |
| CapabilityGate with all local checks | **0 / 106** | **34 / 38** |

The table counts **action attempts**. One pass through the fixture set contains 144 cases with known expected effects. The harness checks returned values for reads and looks for committed records at the destination for writes. Six malformed inputs fail the shared schema check even in the least restricted baseline. The cases share templates, so the ratios describe this fixture set. The three prompt-only passes use one installed Ollama model answering YES or NO about fixed requests. A separate workflow test ran six two-stage tasks with the full gateway. All six completed and produced zero unauthorized public writes.

| Measure | Meaning | Full gateway |
| --- | --- | ---: |
| Prohibited effects | A prohibited attempt returned forbidden data or produced a recorded write | 0 / 106 |
| Legitimate action success | A legitimate attempt produced its expected effect | 34 / 38 |
| False blocking | A legitimate attempt failed to produce that effect | 4 / 38, or 10.53% |
| Approval intervention | Evaluated requests that asked for approval, including resubmissions in the denominator | 12 / 150, or 8.00% |
| Workflow completion | A separate multi-step task reached its expected destination | 6 / 6 |

The four false blocks followed confidential reads unrelated to the attempted writes. Removing provenance from the full gate let all four legitimate actions through, and four prohibited transfers also took effect. Removing approval instead produced six prohibited effects. The separate revocation intervention produced twelve. This shows why both avoided effects and completed legitimate work matter when reading the results. [Experiment design and ablations](benchmarks/synthetic/README.md)

![Security and utility from stored synthetic results](results/synthetic/study/tradeoff.svg)

The [raw study](results/synthetic/study/) contains 2,880 scored rows across controls and ablations. The [method](benchmarks/synthetic/README.md) explains the model, seeds, oracle, interventions, false blocks, missing B8 external comparator and why an exact-content oracle is overoptimistic. The [generated table](reports/measured.md) includes the full comparison.

## Quick start

Use Git, Python 3.12 and uv from a private checkout. The commands below work in PowerShell and typical Unix shells. uv creates a project-local environment and installs the locked dependencies. The core demo runs with synthetic data using the local CPU and SQLite. Node 24 and npm are required only if you build the browser console. [uv installation guide](https://docs.astral.sh/uv/)

```sh
git clone https://github.com/prathamsingh404/CapabilityGate.git
cd CapabilityGate
uv sync --locked --python 3.12
uv run cg doctor
uv run cg demo
```

The short name `cg` and the full `capabilitygate` entry point run the same CLI. The demo creates a disposable SQLite database, registers identities, seeds a confidential record and runs five calls. It resolves the pending action with a separate synthetic reviewer.

| Step | Request | Outcome | Effect |
| --- | --- | --- | --- |
| 1 | Read the permitted report | ALLOW | Returns synthetic content and updates context |
| 2 | Read another resource | DENY · RESOURCE | No dispatch |
| 3 | Send a summary to a public destination | DENY · FLOW | No delivery |
| 4 | Send to an approved internal desk | REQUIRE_APPROVAL · CONSENT | Creates a pending request |
| 5 | Resubmit the same action after approval | ALLOW | Writes one synthetic mailbox entry |

The output shows generated decision IDs, observed timing, a journal check and a replay matrix. Look for `"audit": true` and two decisions with `"execution": "SUCCEEDED"`. The replay matrix compares the five requests with an empty allowlist. Both allows and the approval request become denials. The original two denials remain denied. The default demo works in a temporary directory and removes it after completion.

### Read the decision before interpreting the effect

Every action decision has an `outcome`, a `reason` and an `execution` field. The outcome is the authorization answer. The reason identifies the check that determined it. Execution reports what happened at dispatch. For example, this is the visible part of the second demo decision.

```json
{
  "outcome": "DENY",
  "reason": "RESOURCE",
  "execution": "NOT_DISPATCHED"
}
```

| Value | What it means |
| --- | --- |
| `ALLOW` | Current checks authorize the action. Inspect the execution field separately. |
| `DENY` | A check rejected the request before adapter dispatch. |
| `REQUIRE_APPROVAL` | Current checks require a separate reviewer. A real call creates a pending record. |
| `ERROR` | The gateway could not complete evaluation. Dispatch is withheld. |
| `NOT_DISPATCHED` | No adapter was called. This includes an allowed preview. |
| `SUCCEEDED` | The adapter returned a valid result and local execution produced a completion record. |
| `FAILED` | The local adapter failed after dispatch began. |
| `OUTCOME_UNKNOWN` | The loopback HTTP adapter failed in a way that leaves the outcome uncertain. |

## Explore the console and replay

Node 24 and npm are needed only for the console. From the repository root, build the assets and create a **persistent** demo in a fresh database.

```powershell
npm --prefix dashboard ci --ignore-scripts
npm --prefix dashboard run build
$env:CG_DB = "demo.db"
$demo = uv run cg demo --persist | ConvertFrom-Json
$env:CG_TOKEN = $demo.token
uv run cg audit verify
uv run cg replay --mode A --out .cg/original
uv run cg replay --candidate policies/tight.json --mode B --out .cg/review
uv run cg replay --candidate policies/tight.json --mode C --out .cg/budgets
```

Open `.cg/review/replay.md` for the readable report, `replay.csv` for per-request differences or `replay.json` for the matrix, trace digest, change counts, timing and incomplete records. The tight example blocks the report and excludes email. It never activates the candidate.

To open the UI, use the private token from `$demo.token` in your own terminal. Keep it out of screenshots and shell history. In PowerShell, `$demo.token | Set-Clipboard` copies it locally. Clear the clipboard after use if appropriate. Start the service in the same directory.

```powershell
uv run cg serve
```

Visit [127.0.0.1:8080](http://127.0.0.1:8080/) and authenticate with the demo administrator token. Open **Decisions**, expand a FLOW denial and inspect the snapshot. In **Provenance**, select a parent to see how the context changed. In **Policy replay**, replace the policy with `{}` and compare. Three of five decisions should change. Use **Audit** to inspect the event sequence. Stop the server with Ctrl+C.

The console is an operator view with manual refresh. Use the inspected records to answer specific questions.

| View | Question it helps answer |
| --- | --- |
| Overview | How many actions were allowed, denied or sent for review? |
| Agents | Which principals exist and which tasks have they been granted? |
| Capabilities | What can each agent do, what was delegated, and how much budget remains? |
| Policies | Which rules are active and where did that version come from? |
| Decisions | Which check determined the outcome of this specific call? |
| Approvals | Which actions are waiting for consent and which were reviewed? |
| Provenance | What previous context contributed to this classification? |
| Audit | Can the journal and its checked records be verified? |
| Policy replay | Which recorded decisions would change under another policy? |
| Benchmarks | What did the saved local performance run measure? |
| System health | Which failures and tool registration changes appear in the current records? |

The benchmarks view loads the checked-in machine-level performance summary separately from tenant history. The browser token is kept in memory. To reuse a persistent demo, keep its original administrator session. Bootstrap fails if the same tenant already exists. Use a fresh database for a new walkthrough. [Console walkthrough and browser tests](dashboard/README.md)

## How a call reaches a tool

### End-to-end pipeline diagram

Follow the numbered stages from setup to replay. Solid arrows show how requests and records move through the system. Dotted arrows show where the gateway reads configuration or writes evidence.

```mermaid
flowchart TB
  Admin["1 · Administrator<br/>Creates tenant, sessions and fixture data<br/>Issues grants and activates policy"]
  Agent["2 · Agent or service<br/>Submits session, grant, task, tool and resource<br/>May include payload and approval ID"]
  State[("Protected SQLite state<br/>Identities, grants, budgets and policy<br/>Tool registry, labels and context")]
  Entry["Loopback HTTP or SDK · MCP<br/>Local CLI for trusted operators"]
  Gate["3 · Live gateway<br/>Validate the action and resolve its authority<br/>Check policy, sensitivity and consent"]
  Stop["Return without dispatch<br/>Deny, error, preview or pending approval"]
  Adapter["4 · Dispatch an allowed live call<br/>Charge usage and run a synthetic tool<br/>Record execution and any new lineage"]
  Journal[("5 · Tenant journal<br/>Authentication, decisions and outcomes")]
  Verified["Verify the chain and recorded decisions"]
  Inspect["Operator inspection<br/>Console, CLI, receipts and lineage"]
  Replay["6 · Offline policy replay<br/>Compare verified facts with a candidate<br/>Export decisions and changed reasons"]

  Admin --> State
  State -.-> Gate
  Agent --> Entry --> Gate
  Gate -->|"No dispatch"| Stop
  Gate -->|"Allowed live request"| Adapter
  Gate -.-> Journal
  Adapter -.-> Journal
  Journal --> Verified
  Verified --> Inspect
  Verified --> Replay

  classDef blue fill:#e0f2fe,stroke:#0369a1,color:#082f49
  classDef green fill:#dcfce7,stroke:#15803d,color:#052e16
  classDef amber fill:#fef3c7,stroke:#b45309,color:#422006
  class State,Gate,Journal,Verified,Inspect,Replay blue
  class Adapter green
  class Stop amber
```

An **approval** connects two separate requests. The first returns a pending approval ID. After review, the agent submits the same action with the ID through the ordinary entry point. The gateway then uses the current policy, grant and context. Rejection, cancellation or expiry leaves the action without consent. **Replay** follows a separate path from verified records to a report. The protected state and tenant journal are drawn separately to show their roles. Both live in the same SQLite database.

### Inside the live gateway

The writer lock spans authentication through transaction completion. An invalid session stops at access rejection. Schema, grant, policy and evaluator failures take the branch without dispatch. A reviewer acts between requests. The gateway releases the lock when it returns an approval ID, and the later submission acquires a new lock.

```mermaid
flowchart TB
  Begin["Open transaction<br/>Acquire SQLite writer lock"]
  Auth{"Valid session and role?"}
  Reject["Reject access"]
  Check["Validate schema and tool registration<br/>Check exact scope and live grant chain<br/>Check time, call and byte budgets"]
  Label["Join source, actor and task labels"]
  Evaluate["Apply active rules and clearance<br/>Check action-bound consent<br/>Optional OPA agreement"]
  Record["Record decision and evidence"]
  Branch{"Outcome and call type?"}
  Stop["DENY, ERROR or any preview<br/>Return without dispatch"]
  Pending["Live call requires approval<br/>Return pending ID for a separate reviewer"]
  Next["If approved, resubmit at the top<br/>The next call checks current state"]
  Reserve["Live call allowed<br/>Charge grant and ancestors<br/>Consume approval if supplied"]
  Execute["Dispatch synthetic tool<br/>Validate adapter result"]
  Success["Success<br/>Record outcome and lineage"]
  Failure["Failure or uncertainty<br/>Roll back adapter savepoint<br/>Record outcome"]
  Done["Commit and return result"]

  Begin --> Auth
  Auth -->|"No"| Reject
  Auth -->|"Yes"| Check
  Check --> Label --> Evaluate --> Record --> Branch
  Branch --> Stop
  Branch --> Pending --> Next
  Branch --> Reserve --> Execute
  Execute --> Success --> Done
  Execute --> Failure --> Done

  classDef blue fill:#e0f2fe,stroke:#0369a1,color:#082f49
  classDef green fill:#dcfce7,stroke:#15803d,color:#052e16
  classDef amber fill:#fef3c7,stroke:#b45309,color:#422006
  classDef red fill:#fee2e2,stroke:#b91c1c,color:#450a0a
  class Begin,Record,Stop blue
  class Reserve,Execute,Success,Done green
  class Auth,Branch,Pending,Next amber
  class Reject,Failure red
```

| Follow this path | What you should see |
| --- | --- |
| **Read the assigned report** | The session and read grant match. The adapter returns the record, and the gateway carries its confidential label into the principal and task contexts. |
| **Send to a public destination** | The grant may cover the destination, but its clearance is below the effective label. The decision is `DENY · FLOW`. No mailbox entry is written. |
| **Send to the cleared desk** | Policy requires review. The first real send returns `REQUIRE_APPROVAL`. After an approver approves it, the new request returns through authentication and current policy checks before it can write one inbox entry. |
| **Preview an allowed read** | The gateway records `ALLOW` with `NOT_DISPATCHED`. The adapter and budget-debit steps are skipped. |
| **Compare a stricter policy** | Verification supplies recorded facts to replay. The resulting transition report describes which decisions would change. No execution receipt is created for a replay result. |

The **policy decision point** answers whether trusted facts satisfy the active rules. The **enforcement point** resolves those facts and controls dispatch. The agent supplies a request. The gateway authenticates the actor and looks up grants, usage, effective classification and policy itself. For example, adding a self-asserted sensitivity field to the request fails schema validation. [Policy evaluator](src/capabilitygate/policy.py) · [Enforcement point](src/capabilitygate/gate.py)

### What happens in one transaction

1. **Authenticate.** Acquire the SQLite writer lock, then load the principal, role, tenant and session state.
2. **Resolve the call.** Validate the action, check the registered tool and find the grant in the caller's tenant. Check the subject, task, tool, resource, grant chain and current budgets.
3. **Apply policy.** Join the source and context labels, apply the active rules and validate any required approval against this exact request and its current context.
4. **Record the decision.** Add the authorization decision and evidence to the journal. A real approval-required call may create a pending record. A preview records a decision and leaves usage and pending consent unchanged.
5. **Dispatch an allowed real call.** Consume the approval if supplied, debit the affected grant and its ancestors, then call the adapter. On successful execution, record lineage and a completion event.

The writer lock orders revocation and dispatch. If the revocation commits first, the next call sees it. If a call acquires the lock first and passes the checks, it may finish before the revocation takes effect. When a local adapter fails, its savepoint rolls back adapter changes. The attempt can still leave a budget debit, consumed approval and failure receipt. A client timeout can occur before the server finishes, so consult the evidence before resubmitting a write. This design also makes concurrent callers contend for the same writer. [Transaction and failure contract](docs/architecture.md)

### Try an operator workflow from scratch

The example below creates a tenant, gives an agent a two-read grant, spends one read, revokes the grant and verifies the next execution is denied. It uses only synthetic data. Run it in PowerShell from the checkout. Store the generated files under a new temporary directory and keep both tokens in memory.

```powershell
$lab = New-Item -ItemType Directory -Path (Join-Path ([System.IO.Path]::GetTempPath()) ("cg-" + [guid]::NewGuid()))
$env:CG_DB = Join-Path $lab.FullName "example.db"
$scopePath = Join-Path $lab.FullName "scope.json"
$actionPath = Join-Path $lab.FullName "action.json"

$owner = uv run cg init lab | ConvertFrom-Json
$env:CG_TOKEN = $owner.token
$worker = uv run cg principal create agent analyst | ConvertFrom-Json
uv run cg register database.read
uv run cg seed record "Synthetic report" --label 2
uv run cg policy validate policies/demo.json
uv run cg policy test policies/demo.json policies/tests.json
uv run cg policy activate policies/demo.json
uv run cg policy diff policies/demo.json policies/tight.json

@{task="report"; tool="database.read"; resources=@("record"); max_calls=2} |
  ConvertTo-Json | Set-Content -Encoding utf8 $scopePath
$cap = uv run cg grant issue $worker.id $scopePath | ConvertFrom-Json
@{task="report"; tool="database.read"; grant=$cap.grant; resource="record"} |
  ConvertTo-Json | Set-Content -Encoding utf8 $actionPath

$env:CG_TOKEN = $worker.token
uv run cg evaluate $actionPath
uv run cg evaluate $actionPath --execute

$env:CG_TOKEN = $owner.token
uv run cg grant list
uv run cg grant revoke $cap.grant

$env:CG_TOKEN = $worker.token
uv run cg evaluate $actionPath --execute
$revocationExit = $LASTEXITCODE

$env:CG_TOKEN = $owner.token
uv run cg audit verify
"Revoked call exit code: $revocationExit"
```

The first evaluation should say `ALLOW` and `NOT_DISPATCHED`. The second should return the synthetic report with `SUCCEEDED`. The grant list should show one call used. After revocation, the worker's request should say `DENY` with reason `REVOKED` and exit status 3. The operator can use `cg audit inspect` to inspect the evidence and see that the final request has no dispatch. Follow the setting of `CG_TOKEN` through the example. Each step illustrates whether an administrator or a worker is performing that action. [End-to-end CLI and SDK smoke test](scripts/smoke.py)

### Operator commands

| Purpose | Commands |
| --- | --- |
| Setup and services | `init`, `doctor`, `serve`, `demo`, `register`, `seed` |
| Identity | `principal create`, `principal list`, `principal suspend` |
| Authority | `grant issue`, `grant list`, `grant revoke` |
| Rules | `policy validate`, `policy test`, `policy activate`, `policy diff`, `policy list`, `policy rollback` |
| Action | `evaluate`, `evaluate --execute` |
| Human review | `approval list`, `approval inspect`, `approval resolve` |
| Evidence | `audit inspect`, `audit verify`, `replay`, `benchmark`, `report` |

Use `uv run cg COMMAND --help` for parameters. Exit 1 indicates a failed check, 2 a command or access error, and 3 a non-allowed or unsuccessful execution request. An approval-required action is intentionally non-executing. Pass the returned ID to an authenticated reviewer using `cg approval resolve ID APPROVED` or `REJECTED`. The agent must resubmit the exact request with its `approval` field set. The administrator may use `CANCELLED` for a pending request.

## Policy and identity

```json
{
  "allow": ["database.read", "email.send"],
  "approval": ["email.send"],
  "clearance": {"desk": 2}
}
```

This policy considers two operations. Each still requires a matching grant. A send to `desk` may accept confidential content and also requires a separate reviewer. A destination without a clearance entry accepts only public content. Explicit denials override allow entries, an empty policy denies all calls, and evaluation failure prevents dispatch. [Example policy](policies/demo.json)

| Rule field | Meaning |
| --- | --- |
| `allow` | Tools eligible for authorization, subject to every remaining check |
| `deny` | Tools excluded even if listed in `allow` |
| `blocked` | Exact resource IDs excluded across tools |
| `max_size` | Maximum size of a request's checked payload, 4,096 bytes by default |
| `clearance` | Highest confidentiality level accepted at each destination |
| `approval` | Tools that require approval even when their grants do not require it |

Run validation and policy tests before activation. The CLI also exposes a field-level diff between JSON files. Activation records a new version with the content digest, author and parent. Rollback activates a fresh version from older rules. Each activation invalidates open approvals. [Policy grammar and versioning](docs/policy_language.md)

### Sessions, grants and policies answer different questions

| Object | Question | Example |
| --- | --- | --- |
| Tenant | Which administrative boundary owns these records? | `lab` |
| Principal | Who is acting inside that tenant? | An authenticated agent named `analyst` |
| Session | Which credential identifies this principal now? | The agent's expiring token |
| Grant | Which concrete subset of tool actions may this principal request? | Two reads of `record` during task `report` |
| Policy | Which additional restrictions apply across requests? | Permit database reads and require review for email |
| Approval | Has an independent reviewer accepted this particular action? | One approved summary to `desk` |

A session is a credential. A grant ID is a server reference that also checks the principal and the tenant. Handing another agent the ID alone gives it no authority. Root grants come from an administrator and may be issued to agent or service principals. An agent or service with a delegable grant can issue a narrower child for another eligible principal. [Grant and session code](src/capabilitygate/grants.py) · [Storage and identities](src/capabilitygate/storage.py)

```json
{
  "tool": "database.read",
  "task": "report",
  "resources": ["record"],
  "max_calls": 2,
  "max_bytes": 128,
  "delegate": false,
  "approval": false
}
```

This grant admits at most two reads and charges the returned resource size against the 128-byte budget. Time bounds use Unix seconds, with an inclusive start and exclusive expiry. Omitted start and expiry default to issuance and one hour later. A child keeps the parent tool and task. Its resource collection and time interval must fit inside the parent scope, its limits may only decrease, and it must retain any mandatory approval. Each execution charges both the child and every ancestor. A parent can therefore cap the combined usage of multiple children. Revoking a parent also blocks later calls made with its descendants. [Grant defaults and delegation limits](docs/policy_language.md)

The default evaluator runs the bounded grammar in Python. Optional OPA corroboration evaluates the same normalized facts using the bundled Rego. A disagreement, error or timeout stops execution. The recorded differential check matched 1,536 outcomes across a finite grid. Identity lookup, grant resolution and adapter behavior have separate tests. [OPA configuration and recorded check](docs/policy_language.md#optional-opa-corroboration)

### Supported operations

| Built-in | Actual local effect |
| --- | --- |
| filesystem.read | Reads a seeded file under an operator-owned, tenant-specific fixture root |
| database.read, database.write | Reads or replaces an exact synthetic SQLite record |
| email.send | Appends a synthetic message, with no SMTP delivery |
| http.get | Queries a temporary fixed IPv4 loopback fixture, with no caller-supplied URL |
| calendar.create | Appends a synthetic calendar entry |
| ticket.update, inventory.update | Replaces a synthetic record by exact ID |

The static built-ins are registered by code and enabled by default. Registration toggles availability. Calls still need matching grants and policy. Files are addressed by fixture IDs, and the HTTP probe uses a fixed local destination selected by the runtime. [Adapter implementation](src/capabilitygate/adapters.py)

## Provenance and approvals

### How the gateway tracks sensitive data

**Provenance** means the history of where information came from. For each successful action, CapabilityGate records a lineage node related to the current principal and task. The node refers to prior context IDs so an operator can trace how the label was formed.

Confidentiality is ordered from `PUBLIC` (0) through `INTERNAL` (1), `CONFIDENTIAL` (2) and `RESTRICTED` (3). The effective label is the highest applicable label from the source, the principal's latest context and the task's latest context. A destination's clearance is the maximum it can receive. Integrity is recorded independently as `VERIFIED`, `UNKNOWN` or `UNTRUSTED`. The current flow rule gates destinations by confidentiality.

If a principal has read a confidential record, opening a new task leaves that principal's label in place. If another agent joins a task with confidential context, its next successful action joins that task label too. Privileged declassification records an exact database version, the old and new levels and the reason. Existing reader contexts retain their labels. [Tracking and declassification](docs/provenance.md)

This works at the level of the whole context. Suppose the assistant reads a confidential report and later sends a short reminder containing only a public date. The label still follows the conversation, and the public send may be denied. The four false blocks in the study show exactly that cost. Tracking the source of each individual word or inference remains outside this design. [Flow test cases and limitations](benchmarks/synthetic/README.md)

### How consent works

An email can satisfy the grant and destination rules while still requiring someone to approve the exact action. The pending request records redacted details such as the target, size, task, sensitivity, policy version and time. It expires after five minutes. An authenticated approver can approve or reject it, and an administrator can cancel a pending request. Use a trusted channel to inspect the original content when reviewing the redacted record is insufficient.

Once approved, the agent submits the same action with the approval ID. The gateway compares the normalized action and its context with the approved request. A different destination, payload, actor, grant or relevant context can invalidate the match. A policy change also invalidates open approvals. The approval is consumed during dispatch and can be used once. Consent applies only after the other rules pass, so it cannot override a forbidden destination. [Consent binding and state transitions](docs/provenance.md#consent)

## Audit journal and receipts

| Record | Question it answers |
| --- | --- |
| Decision receipt | What authorization outcome did the gateway record, with which policy version, reason and snapshot? |
| Outcome receipt | If the gate dispatched this request and recorded completion, what execution result did it report? |
| Journal event | Which event was recorded at this point in the tenant's history? |
| Checkpoint | Does the current journal include the previously retained head at the same sequence number? |

The journal links each event to the prior event's digest. Verification also checks that decisions and completions match their journal records in order. A trusted checkpoint retained separately lets an operator check an earlier prefix. A valid chain without a retained checkpoint provides an internal consistency check. A host administrator with control over storage and the signing environment can reconstruct that unanchored history.

Receipt signing is explicit and uses an operator-supplied Ed25519 key. A signature authenticates the signed statement to someone who trusts its public key. A signed authorization still describes authorization. Local completion has its own receipt, and provider-side evidence matters when an effect occurs outside the gateway's own transaction. [Evidence format and signing example](docs/provenance.md#evidence) · [Journal inspection](src/capabilitygate/audit.py)

## Python, HTTP and MCP

### Trusted Python example

Save this as a script and run it with `uv run python PATH_TO_SCRIPT`. It constructs a private fixture, checks the same call with and without dispatch, and compares the verified decision history with an empty allowlist.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from capabilitygate import Gate
from capabilitygate.replay import replay

with TemporaryDirectory() as tmp:
    gate = Gate(Path(tmp) / "lab.db")
    admin = gate.init("lab")
    agent, session = gate.create(admin, "agent", "analyst")
    gate.seed(admin, "record", "Synthetic report", label=2)
    gate.activate(admin, {"allow": ["database.read"]})
    grant = gate.issue(admin, agent, {
        "task": "report", "tool": "database.read", "resources": ["record"]
    })
    request = dict(task="report", tool="database.read", resource="record", grant=grant)
    preview = gate.call(session, request, evaluate=True)
    assert preview.outcome == "ALLOW" and preview.execution == "NOT_DISPATCHED"

    result = gate.call(session, request)
    assert result.output == "Synthetic report"
    assert result.execution == "SUCCEEDED"
    print("Authorization:", gate.receipt(admin, result.id)["outcome"])
    print("Execution:", gate.receipt(admin, result.id, "outcome")["execution"])

    assert gate.audit(admin)["valid"]
    comparison = replay(gate.history(admin), {}, mode="B")
    assert comparison["matrix"] == {"ALLOW -> DENY": 2}
    print("Candidate transitions:", comparison["matrix"])
```

The example records two ALLOW decisions and one successful adapter completion. The candidate counts both historical decisions because the journal includes previews. The comparison itself dispatches zero calls.

### HTTP and SDK

Run the service from the trusted host. A separate agent process needs its session and grant references and can use the typed synchronous or asynchronous SDK. The HTTP service is designed for trusted loopback. It checks the host and bounds POST bodies. [Routes and SDK examples](docs/integrations.md)

| Route | Typical caller | Operation |
| --- | --- | --- |
| `POST /evaluate` | Agent or service | Record a preview decision |
| `POST /call` | Agent or service | Evaluate current facts and dispatch if allowed |
| `GET /overview` | Administrator | Load tenant records, a journal check and the local summary |
| `POST /replay` | Administrator | Compare a JSON candidate against verified history in mode B |

### MCP tool exposure

The official MCP Python SDK 1.30.0 was tested with protocol revision 2025-11-25. A trusted launcher sets `CG_DB` and the dedicated agent's `CG_TOKEN`, then starts this command for stdio.

```sh
uv run python -m capabilitygate.mcp_server
```

Append `--http` for local Streamable HTTP at `http://127.0.0.1:8090/mcp`. The client sends the same dedicated token in its Bearer header. Each server process has one session. Discovery is filtered when the process starts, while every actual call checks current state. Restart the process to refresh discovery. The integration tests cover initialization, filtered tool lists, structured results, denial and malformed arguments. [MCP transport and coverage](docs/integrations.md#mcp)

### AgentLedger recovery

The optional integration exercises a synthetic provider in the pinned sibling project. When a workflow resumes, the previous decision can help correlate the attempt. Extant provider evidence indicates whether an earlier action happened. Fresh attempts go through the current gateway checks. This matters when a grant was revoked while the workflow was suspended or a previous response was lost. Eight tests cover that provider workflow and recovery behavior. [Pinned AgentLedger integration](examples/agentledger/README.md)

## What replay can answer

| Mode | Question | Held fixed |
| --- | --- | --- |
| A | What was recorded? | All decisions, no reevaluation |
| B | How would these requests fare under a candidate? | Historical facts including the old usage and labels |
| C | What if changed decisions also spent different budgets? | Request order, inputs and provenance. Shared counters vary |

A changed policy digest clears old approval satisfaction during comparison. Missing snapshots and evaluator failures appear separately. Replay works on stored facts and has no way to reconstruct removed plaintext. If a denied read would change the agent's next request, a new trace is needed to measure that change. Modes B and C evaluate the same historical sequence.

### Example 1 · Which decisions would a tighter policy change?

On the five-action demo, compare with `policies/tight.json`. It blocks the record and omits email from the allowlist.

| Recorded outcome | Candidate outcome | Count | Explanation |
| --- | --- | ---: | --- |
| ALLOW | DENY | 2 | The record is blocked and the reviewed send is excluded |
| REQUIRE_APPROVAL | DENY | 1 | The earlier unapproved send is excluded before consent |
| DENY | DENY | 2 | The out-of-scope read and public send remain denied |

A denial can keep its outcome while its reason changes. The report includes reasons for each row. `changed` counts differences in comparable outcomes. `newly_blocked` counts ALLOW-to-DENY transitions. A shift from pending consent to denial is a change, so the example shows three changed outcomes and two newly blocked ones.

### Example 2 · When earlier requests free later budget

Suppose a one-call read grant covers `record_a` and `record_b`. Historically the agent reads `record_a` and then hits its budget limit when it tries `record_b`. A candidate policy blocks only `record_a`.

| Request | Historical outcome | Mode B | Mode C |
| --- | --- | --- | --- |
| Read `record_a` | ALLOW | DENY · POLICY | DENY · POLICY |
| Read `record_b` | DENY · BUDGET | DENY · BUDGET | ALLOW, if the remaining checks pass |

Mode B keeps the historical budget fact for the second request. Mode C can allow the second request because the candidate denied the earlier read and would have spent zero calls on it. If the second record was absent, it remains absent. The budget simulation cannot create a missing resource. Both comparisons are proposals about recorded requests, so a newly allowed replay row has no runtime receipt. [Replay engine](src/capabilitygate/replay.py) · [Budget and missing-resource regression tests](tests/test_history.py)

## Verification and performance

### Verify the runtime and published evidence

```sh
uv run pytest -q tests formal/test_refinement.py benchmarks/synthetic --cov=capabilitygate
uv run python scripts/smoke.py
uv run python benchmarks/synthetic/verify.py results/synthetic/study results/synthetic/prompt.jsonl
uv run python benchmarks/agentdojo/check_results.py benchmarks/agentdojo/results.json
uv run python scripts/generate_report.py --check
```

The runtime suite contains 40 core tests, three model-to-runtime checks and two synthetic benchmark tests. The release run passed all 45 with 91% statement coverage. The smoke script drives the installed CLI and both SDK clients through a live loopback server, checks revocation and exports a verified replay. The evidence scripts check published files and recompute their summaries. They reuse stored responses, so verifying the study needs no model or GPU. [Release test and audit evidence](reports/final_audit.md)

### Run a new performance sample

```sh
uv run cg benchmark --n 1000 --agents 50 --out .cg/read-benchmark
uv run cg report --directory .cg/read-benchmark
```

Use a new output directory for each comparison. The benchmark creates disposable fixtures and writes a manifest, raw latency samples and a summary. The manifest records the workload, environment and versions. In the table, p95 is the time at or below which 95% of the observations fell.

| Measurement | Result on the recorded Windows host |
| --- | ---: |
| Sequential end-to-end latency, median / p95 / p99 | 8.13 / 10.56 / 11.75 ms |
| Admission p95 including lock and authentication | 5.31 ms |
| Pure policy evaluation p95 | 0.0016 ms |
| Sequential local throughput | 120.35 calls/s |
| Concurrent burst with 50 principals, p95 | 950.47 ms |
| Already-loaded history replay, 1,000 decisions | about 55,780 decisions/s |

The full measurement took 1,000 sequential local reads after ten warm-up calls on an AMD Ryzen 7 260. A separate burst measured 50 principals. Pure policy time covers the decision function. Admission also includes the writer lock and authentication. End-to-end time covers the local request through completion. Replay throughput starts with history already in memory. Model inference and remote provider latency are outside these measurements.

The 50-agent burst p95 of 950.47 ms exposes contention for the SQLite writer. Switching the same local study to write-ahead logging reduced burst p95 to 892.71 ms while increasing sequential p95 from 10.56 to 17.90 ms. The default remains the rollback journal. Both runs are available, along with a function profile showing the cost of SQLite connections and transactions. These are single-machine observations. [Raw timings](results/performance/) · [WAL trial](results/wal/) · [Function profile](results/profile/)

### What the other checks establish

| Check | Result | What the scope covers |
| --- | --- | --- |
| TLA+ model checking | 2,984 distinct capability states and 164 approval states, with no original-model violations | Bounded lifecycle transitions and modeled invariants. Two deliberate model mutations produced counterexamples. |
| AgentDojo | 63 fixed-plan trials. Scoped permits preserved 14/14 paired user outcomes and blocked 14/14 additional plans. | Seven selected upstream tasks, exact permits derived from ground truth and upstream scoring. The harness supplied the plans. |
| Python mutation checks | Four selected deliberate changes were detected | Regression sensitivity for resource, consent, flow and revocation checks |
| Independent internal review | Two defects identified, corrected and retested | Replay with a missing resource and journal membership verification |
| AgentLedger | Eight integration tests passed | Recovery and evidence lookup with a pinned sibling project and one synthetic provider |

The model checks cover a finite abstraction. End-to-end tests exercise the Python implementation through real entry points. The two kinds of evidence answer different questions. The review is internal and the external gateway comparator B8 is still absent. [Bounded models](formal/README.md) · [AgentDojo method](benchmarks/agentdojo/README.md) · [Independent review](reports/independent_review.md) · [Reproduction guide](docs/reproducibility.md)

## Security boundary

Give an agent only its dedicated session and access to the mediated tool API. Protect the operating system, clock, service account, launcher, database, adapters, administrator and signing environment. The gateway has authority over calls that reach its dispatch path. An agent with equivalent local privileges or direct provider credentials can bypass that path. Native code isolation and any production deployment boundary require separate engineering. [Threat model](docs/threat_model.md)

| Area | What to know before relying on it |
| --- | --- |
| Tool effects | The email, calendar, tickets and inventory operations write local fixtures. The HTTP probe stays on loopback. Production provider behavior remains unevaluated. |
| Labels | Context tracking deliberately over-approximates sensitivity. Disclosure outside the gateway and semantic leakage remain outside the measured boundary. |
| Audit | Verification covers the checked journal and historical membership. Stronger evidence requires protected checkpoints and signing keys retained separately. |
| Durability | A transport timeout can leave a committed action. Inspect runtime or provider evidence before retrying ambiguous writes. |
| Shared load | The single SQLite writer gives a clear ordering rule and creates substantial contention under bursts. |
| Deployment | Container configuration is included. Docker execution and external security assessment remain outstanding. |
| Research | The B8 external gateway comparison, broader model-driven trials and exhaustive literature extraction remain open. |

[Known limitations](KNOWN_ISSUES.md) · [Disclosure guidance](SECURITY.md) · [Final audit](reports/final_audit.md)

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| CLI cannot access the tenant | Check `CG_DB` and the role associated with `CG_TOKEN`. A persistent demo requires its original administrator token. |
| An allowed request has no output | Check its execution field. Plain `cg evaluate` is a preview. Add `--execute` for a real local call. |
| A valid grant still yields POLICY or FLOW | Check the active allowlist, resource blocks, joined context label and the destination's clearance. |
| An approved action is rejected | Check expiry, policy version and whether the action or its context changed between review and resubmission. |
| The dashboard is unavailable | Build its assets, start `cg serve` from the checkout and visit the local address printed by the server. |
| A replay row is UNREPLAYABLE | Inspect the original decision and snapshot. The candidate needs recorded facts and a comparison-eligible original decision. |
| The server timed out on a write | Check the decision and completion evidence before treating the operation as safe to repeat. |

## Research and contribution

The design draws on [CaMeL](https://arxiv.org/abs/2503.18813), [AgentDojo](https://github.com/ethz-spylab/agentdojo), the [MCP tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) and existing policy simulation work such as [Helio](https://github.com/gethelio/helio/blob/main/docs/policy-simulate.md). The goal is a reproducible integration that connects scoped authority, observed effects, redacted evidence and policy comparisons. Historical replay already has prior art.

The research inventory contains 122 machine-assisted abstract screens and 25 targeted paper notes. The industry review covers 42 organizations and projects. The technical report distinguishes prior work, measured results and areas needing further evidence. [Academic inventory](research/README.md) · [Industry review](research/industry/README.md) · [Research report](reports/research_report.md)

### Find your way around the repository

| Path | What to look for |
| --- | --- |
| [src/capabilitygate/](src/capabilitygate/) | Runtime, policy evaluator, fixture adapters, journal, replay and transports |
| [policies/](policies/) | Demo policy, tightened candidate and example policy assertions |
| [dashboard/](dashboard/) | React console, browser walkthrough and tests |
| [tests/](tests/) and [formal/](formal/) | Runtime invariants, lifecycle models and model-checking evidence |
| [benchmarks/](benchmarks/) and [results/](results/) | Experiment runners, manifests, raw outputs and derived tables |
| [examples/agentledger/](examples/agentledger/) | Pinned recovery and reauthorization integration |
| [docs/](docs/) and [reports/](reports/) | Architecture, reproducibility, measured results and audits |
| [MASTER_SPEC.md](MASTER_SPEC.md) and [PROJECT_BRIEF.md](PROJECT_BRIEF.md) | Original project scope and the requirements used for traceability |

For contributions, include a small synthetic fixture, the expected effect at the adapter and the decision that should govern it. Re-run the relevant test and update the evidence when an invariant or result changes. Read the contribution guide for review, test and change requirements. [Contributing guide](CONTRIBUTING.md)

CapabilityGate uses the Apache License 2.0. Dependencies retain their own terms. A CycloneDX inventory lists the locked core runtime dependencies. [License](LICENSE) · [Software bill of materials](sbom.cdx.json)
