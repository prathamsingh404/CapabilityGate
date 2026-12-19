# CapabilityGate operator console

An administrator can inspect the tenant's records and test candidate policies. The console reads the same SQLite-backed service that processes agent actions. It never activates a policy, resolves an approval or runs a tool.

![The local console showing a five-decision synthetic demonstration](overview.png)

## Run from a checkout

Use Node 24, npm and uv. The commands below assume the repository root and a fresh synthetic database. If you already have a database, use its existing administrator token and skip the demo command.

```sh
uv sync --locked --python 3.12
npm --prefix dashboard ci --ignore-scripts
npm --prefix dashboard run build
uv run cg demo --persist
uv run cg serve
```

Open [the loopback console](http://127.0.0.1:8080/) and enter the token printed by the demo. Treat the token like a password. Use only the trusted local server. API calls use same-origin authorization headers. The UI keeps its session in memory without local storage or URL parameters. Disconnect clears UI state. It does not revoke a token at the server. Do not share an unlocked browser.

## Inspect the demonstration

- Overview counts five decisions, including one initial approval request. Two operations have successful completion receipts. The chart legend also presents the counts as text.
- Agents links principals to tasks through existing grants. Capabilities displays the current grant state, ancestor restrictions and usage. Status reflects the snapshot and browser clock. Only the server authorizes an action.
- Policies shows validation, activation and history. Expand a row to inspect the actual rules and digest.
- In Decisions, filter for `FLOW` and expand the row. The rejected transfer lacks a dispatch. Approvals records the separate review of the permitted destination.
- In Provenance, select a parent or child to follow the context join. The graph shows immediate neighbors. The searchable table provides access to every recorded node.
- Audit checks the journal with each snapshot. Keep trusted checkpoints separately if you need truncation detection. Refresh itself adds administrative audit events.
- In Policy replay, replace the active policy with `{}` and choose **Compare policy**. On the unmodified five-action demo, three outcomes change. Inspect the transition table for reasons. This runs mode B with historical facts fixed. Candidate changes are discarded on navigation or refresh.
- Benchmarks loads the optional machine-level file `results/performance/summary.json`. Its measurements are independent of this tenant. System health identifies recorded failures and registry overrides.

A refresh requests a new snapshot, without background polling. The backend reads record categories separately, so concurrent operations can appear partially until the next refresh. The console loads all tenant records before filtering and pagination. It is designed for local research datasets.

## Checkpoint CG-018

**Objective and requirements.** Section 26, all eleven local views. The implementation uses [React](https://react.dev/reference/react/useState), [TypeScript](https://www.typescriptlang.org/tsconfig/strict.html), [Vite](https://vite.dev/guide/), [Lucide](https://lucide.dev/guide/packages/lucide-react) and [Recharts](https://recharts.github.io/en-US/guide/installation/). See src/model.ts for the data contract, src/views.tsx for record inspection, src/ring.tsx for the chart and src/main.tsx for session handling.

**Tests and results.** The backend CLI, performance, API and slice checks passed before UI integration. Run the following after the build. The browser test requires a local Chrome installation. Set `CG_BROWSER=msedge` to select Edge if installed.

```sh
npm --prefix dashboard test
npm --prefix dashboard audit
node dashboard/test/console.mjs
```

Two data-model tests passed. The local browser test passed on Chrome 159.0.8154.108. It creates a disposable demo database, starts the actual loopback service, rejects an invalid token, loads every view, filters records, follows lineage, rejects a malformed candidate, checks a deny-all replay and visits the mobile layout before disconnecting. It uses no production account or browser profile. The overview image came from that test.

**Security review and status.** PASS for this local workflow. Keep the service, assets, host and browser trusted. There is no hard session isolation from a hostile browser extension, no independent audit anchor in the UI and no hosted identity integration. Further checks should include assistive technology and browsers beyond local Chrome.
