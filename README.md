# CapabilityGate

**Local authorization and policy regression testing for AI agents** · Python 3.12 · SQLite · MCP · Apache-2.0

An assistant can legitimately read an internal report and still have no business sending its contents to a public address. CapabilityGate checks the particular action that crosses the tool boundary. It authenticates the caller, resolves task-scoped authority, checks the destination and data sensitivity, and asks for separate approval when required. A denial leaves the underlying synthetic tool untouched.

The second use case is policy review. Suppose you tighten a rule on Monday. Which of last week's calls would have failed? Which previously denied actions would become possible? The replay engine evaluates recorded facts without dispatching tools, exports the changed decisions and flags records it cannot reconstruct.

**Research preview.** All built-in operations use local synthetic fixtures. This repository includes a working gateway, operator console, Python clients, CLI, formal models and reproducible experiments. There is no production email, payment, shell or arbitrary network connector. Read the [threat model](docs/threat_model.md) before trying an integration.

[Run the demo](#quick-start) · [Inspect the evidence](#what-the-experiments-showed) · [Research report](reports/research_report.md) · [Requirement matrix](REQUIREMENTS_MATRIX.md) · [Known issues](KNOWN_ISSUES.md)

![CapabilityGate console with the five decisions and verified local audit chain](dashboard/overview.png)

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

The units above are **action attempts**. A separate B7 workflow test completed six two-stage tasks. The corpus contains correlated variants, including six malformed inputs that even the unrestricted baseline rejects. The prompt-only row pools three seeds from one installed Ollama model asked to choose YES or NO. It is a narrow decision experiment. It does not establish how arbitrary agents or models behave.

![Security and utility from stored synthetic results](results/synthetic/study/tradeoff.svg)

The [raw study](results/synthetic/study/) contains 2,880 scored rows across controls and ablations. The [method](benchmarks/synthetic/README.md) explains the model, seeds, oracle, interventions, false blocks, missing B8 external comparator and why an exact-content oracle is overoptimistic. The [generated table](reports/measured.md) includes the full comparison.

## Quick start

Use a private checkout and [uv](https://docs.astral.sh/uv/). The core demo requires no model, API key, GPU, external database or Docker service.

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

The JSON contains generated identifiers, real timing, a journal check and a replay matrix. A successful run reports `"audit": true`. The deny-all comparison changes both ALLOW decisions and the approval request to DENY. The original two denials remain denied. Temporary data disappears when the command exits.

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

The console supports 11 views, search, expandable rows and manual refresh. Its benchmarks view loads the checked-in local performance summary separately from tenant history. See the [browser walkthrough and tests](dashboard/README.md). To reuse a persistent demo, keep its original administrator session. Running bootstrap twice for the same tenant fails by design.

## How a call reaches a tool

```mermaid
flowchart TD
  Agent[Untrusted agent] --> Transport[HTTP or MCP]
  Transport --> Identity[Authenticate tenant and principal]
  Identity --> Facts[Validate schema and resolve grant chain]
  Facts --> Join[Join actor and task context]
  Join --> PDP[Evaluate policy and consent]
  PDP -->|DENY or ERROR| Stop[No dispatch]
  PDP -->|REQUIRE_APPROVAL| Queue[Pending review]
  Queue -->|New request with approval| Identity
  PDP -->|ALLOW on execution request| Reserve[Consume consent and reserve budgets]
  Reserve --> Dispatch[Controlled fixture adapter]
  Dispatch --> Outcome[Outcome and lineage]
  PDP --> Evidence[Decision evidence]
  Outcome --> Journal[SQLite audit journal]
  Evidence --> Journal
  Journal --> History[Verified historical snapshots]
  History --> Compare[Offline policy comparison]
```

The policy decision point in [policy.py](src/capabilitygate/policy.py) evaluates normalized facts. The enforcement point in [gate.py](src/capabilitygate/gate.py) controls the only supported dispatch path. SQLite serializes mutable state from authentication through commit. An ALLOW preview is a decision with `NOT_DISPATCHED`. It is never a reusable execution ticket.

### Try an operator workflow from scratch

The example below uses a new database, separate agent and administrator sessions, two JSON files and one exact resource. Run it in PowerShell from the checkout. Use only synthetic data. Shell access remains privileged.

```powershell
$env:CG_DB = "example.db"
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
  ConvertTo-Json | Set-Content -Encoding utf8 scope.json
$cap = uv run cg grant issue $worker.id scope.json | ConvertFrom-Json
@{task="report"; tool="database.read"; grant=$cap.grant; resource="record"} |
  ConvertTo-Json | Set-Content -Encoding utf8 action.json

$env:CG_TOKEN = $worker.token
uv run cg evaluate action.json
uv run cg evaluate action.json --execute

$env:CG_TOKEN = $owner.token
uv run cg grant list
uv run cg grant revoke $cap.grant
uv run cg audit verify
```

Repeat the call under the worker token after revocation. The reason should be `REVOKED` and exit status 3. The operator can use `cg audit inspect` to see the decision without an associated dispatch. The separate [smoke test](scripts/smoke.py) exercises this workflow and both network clients without printing tokens.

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

This [example](policies/demo.json) permits consideration of two operations. Each still requires a matching grant. Only the desk may accept confidential content under these settings. Explicit tool denials override allow entries. A default destination has clearance 0. Empty rules deny all. Missing or failed evaluation cannot execute.

A session authenticates one tenant and principal. A grant further narrows that subject to one operation, task, exact resource collection, time window and count and byte limits. Grants are opaque server references. Each child can only narrow its parent. Execution charges every ancestor. Suspension, expiry and revocation apply to later checks.

The default evaluator implements a bounded grammar. Optional OPA corroboration compares a fixed Rego policy and rejects disagreement or failure. [Policy reference and OPA check](docs/policy_language.md) · [Architecture and timing](docs/architecture.md)

### Supported operations

| Built-in | Actual local effect |
| --- | --- |
| filesystem.read | Reads a seeded file under an operator-owned, tenant-specific fixture root |
| database.read, database.write | Reads or replaces an exact synthetic SQLite record |
| email.send | Appends a synthetic message, with no SMTP delivery |
| http.get | Queries a temporary fixed IPv4 loopback fixture, with no caller-supplied URL |
| calendar.create | Appends a synthetic calendar entry |
| ticket.update, inventory.update | Replaces a synthetic record by exact ID |

The static built-ins are registered by code and enabled by default. Registration toggles availability. It does not grant permission. There is no dynamic module import or arbitrary path, shell or general HTTP tool.

## Python, HTTP and MCP

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from capabilitygate import Gate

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
    result = gate.call(session, request)
    assert result.execution == "SUCCEEDED"
    print(result.output)
    print(gate.receipt(admin, result.id))
    print(gate.receipt(admin, result.id, "outcome"))
```

This example runs in the trusted host. Use the [sync or async HTTP client](docs/integrations.md) for separate agent processes. The `POST /call` route executes an eligible action. `POST /evaluate` is a preview. Administrative views are role checked. Only trusted loopback is supported.

The official MCP Python SDK 1.30.0 was tested with revision 2025-11-25. A trusted launcher sets `CG_DB` and a dedicated agent's `CG_TOKEN` and runs `uv run python -m capabilitygate.mcp_server` for stdio. Append `--http` for the local streamable HTTP service at port 8090. Discovery is filtered when the process starts. Execution always checks current state. See [protocol coverage](docs/integrations.md) and [AgentLedger recovery](examples/agentledger/README.md).

## What replay can answer

| Mode | Question | Held fixed |
| --- | --- | --- |
| A | What was recorded? | All decisions, no reevaluation |
| B | How would these requests fare under a candidate? | Historical facts including the old usage and labels |
| C | What if changed decisions also spent different budgets? | Request order, inputs and provenance. Shared counters vary |

A changed policy digest invalidates old approval satisfaction during comparison. Missing snapshots and evaluator failures appear separately. The engine cannot reconstruct removed plaintext or predict a new conversation. For example, a newly denied read might prevent a later send from ever being proposed. Mode B still evaluates that historical send. Mode C does not generate new agent actions either.

## Verification and performance

```sh
uv run pytest -q tests formal/test_refinement.py benchmarks/synthetic --cov=capabilitygate
uv run python scripts/smoke.py
uv run cg benchmark --n 1000 --agents 50
uv run cg report
uv run python scripts/generate_report.py --check
```

| Measurement | Result on the recorded Windows host |
| --- | ---: |
| Sequential end-to-end latency, median / p95 / p99 | 8.13 / 10.56 / 11.75 ms |
| Admission p95 including lock and authentication | 5.31 ms |
| Pure policy evaluation p95 | 0.0016 ms |
| Sequential local throughput | 120.35 calls/s |
| Concurrent burst with 50 principals, p95 | 950.47 ms |
| Already-loaded history replay, 1,000 decisions | about 55,780 decisions/s |

The full measurements use 10 warm-up calls followed by 1,000 local reads on an AMD Ryzen 7 260. No model inference is included. The 50-agent tail reflects writer contention. The WAL trial reduced burst p95 slightly and made sequential calls slower. We retained the rollback journal. [Raw timings](results/performance/) · [WAL trial](results/wal/) · [Function profile](results/profile/) · [Reproduction guide](docs/reproducibility.md)

- **Formal models** — TLC explored 2,984 distinct capability states and 164 approval states. Two deliberate mutations produced counterexamples. These are [bounded checks](formal/README.md), with no runtime proof.
- **AgentDojo** — [63 fixed-plan trials](benchmarks/agentdojo/README.md) used seven upstream workspace tasks and two additional injection plans. Exact permits preserved 14/14 paired user outcomes while blocking 14/14 extra plans. Grants were derived from intended ground truth. No LLM planned those trajectories.
- **AgentLedger** — [Eight tests](examples/agentledger/README.md) exercise recovery and evidence lookup with the pinned sibling project and a synthetic provider.
- **Audit** — [An independent internal review](reports/independent_review.md) found two defects in replay and evidence membership. Both were corrected and retested. The [final assessment](reports/final_audit.md) lists remaining limitations.

## Security boundary

The operating system, trusted launcher, clock, SQLite directory, installed adapters, administrator and signing environment must be protected. An agent with equivalent local privileges can bypass the service. The gateway does not sandbox native code, guarantee all semantic disclosure is prevented or make a hash chain immutable. Identities and contexts crossing unmediated channels are outside scope. No external security certification has been performed.

[Provenance and signatures](docs/provenance.md) · [Threat model](docs/threat_model.md) · [Disclosure guidance](SECURITY.md) · [Known limitations](KNOWN_ISSUES.md)

## Research and contribution

The design draws on [CaMeL](https://arxiv.org/abs/2503.18813), [AgentDojo](https://github.com/ethz-spylab/agentdojo), the [MCP tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) and existing policy simulation work such as [Helio](https://github.com/gethelio/helio/blob/main/docs/policy-simulate.md). The goal is a reproducible integration that connects scoped authority, observed effects, redacted evidence and policy comparisons. Historical replay already has prior art.

The [academic inventory](research/README.md) contains 122 machine-assisted abstract screens and 25 targeted paper notes. The [industry review](research/industry/README.md) covers 42 organizations and projects. The [technical report](reports/research_report.md) separates reported prior results, measurements, hypotheses and limitations. Original requirements remain in [MASTER_SPEC.md](MASTER_SPEC.md) and [PROJECT_BRIEF.md](PROJECT_BRIEF.md).

Read [CONTRIBUTING.md](CONTRIBUTING.md) for tests and change requirements. The project uses the [Apache License 2.0](LICENSE). Dependencies retain their own terms. The [CycloneDX inventory](sbom.cdx.json) covers the locked core runtime.
