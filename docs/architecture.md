# Architecture and operating contract

Administrators manage a private database with the CLI or Python library. Local HTTP, MCP and SDK requests converge on Gate.call. Agents must run separately from the service account. Import privileges or filesystem access to that account defeat isolation.

| Module | Responsibility |
| --- | --- |
| storage | Initialize sessions, tenant objects and journal tables. Resolve roles and serialize writes |
| grants | Compare parent and child scopes, resolve time, scope and remaining budgets |
| policy | Validate normalized snapshots and evaluate facts without side effects |
| gate | Construct facts, check approval, reserve budgets, dispatch and record results |
| approvals, flow | Bind consent to a canonical action and maintain context labels |
| audit, replay | Check evidence, sign exports and compare decisions offline |
| adapters | Keep fixture effects within SQLite, approved files or a fixed loopback probe |
| api, mcp_server, sdk, cli | Authenticate requests and provide operator tools |

## Operation order

Each transaction takes `BEGIN IMMEDIATE` before reading the trusted clock, session, policy, grants and consent. This writer lock serializes checks through dispatch. Revocation committed first prevents later calls. If execution wins, revocation waits. Expiration is measured at admission under the lock. An admitted call may finish later. The SQLite busy timeout is ten seconds.

The journal records authentication, optional approval creation, decision, digest of the receipt, optional consumption, dispatch, lineage on success and completion. A preview ALLOW creates no dispatch. Adapter errors roll back the adapter savepoint but preserve the charge, consumed consent and failed receipt. A nonempty request ID cannot be dispatched twice for a principal. This is a deduplication mechanism, without exactly-once delivery guarantees.

Local writes commit with their budgets, evidence and context nodes. A lost response, interrupted transaction or HTTP timeout may require reconciliation. Do not retry an uncertain write automatically. No external provider is present.

## Session and storage lifecycle

The initial session expires after 30 days. Other sessions default to one hour. Create another administrator before the last one expires. Each identity has a single role. Replace identities and suspend old ones for role changes. A grant reference confers no authority without the corresponding authenticated subject.

The initial schema stores session hashes, objects keyed by tenant, kind and ID, and a per-tenant sequence of journal entries. Object rows may contain plaintext synthetic content. Directory permissions, credentials and backups belong to the operator. No migration from unrelated databases, automatic retention, distributed lock or cross-node revocation is provided. Repository code is trusted. No arbitrary plugin execution is allowed.
