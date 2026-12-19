# Recovery with AgentLedger

A privileged host runs an AgentLedger workflow that requests **one synthetic email**. CapabilityGate writes the message into its own SQLite outbox. There is no SMTP client, real mailbox or hosted service. The two runtimes use separate databases and real commit boundaries.

## Run the integration tests

From the CapabilityGate root, use the tested AgentLedger revision as a sibling checkout. The first command creates a new directory. Skip cloning if the exact revision is already available.

```sh
git clone https://github.com/prathamsingh404/Agent-ledger.git ../AgentLedger
git -C ../AgentLedger checkout --detach c11e93c104eec54d69e8dc470fba426bee1a4806
uv run --isolated --locked --python 3.12 --with ../AgentLedger python -m pytest examples/agentledger -q
```

This optional test environment builds AgentLedger 0.1.0rc1 from that checkout. Core installation does not depend on it.

## Why the provider sits on the publish path

AgentLedger's [Tool](https://github.com/prathamsingh404/Agent-ledger/blob/c11e93c104eec54d69e8dc470fba426bee1a4806/src/agentledger/tools.py) interface is restricted to pure and read-only actions. The [Provider contract](https://github.com/prathamsingh404/Agent-ledger/blob/c11e93c104eec54d69e8dc470fba426bee1a4806/src/agentledger/effects.py) and [dispatch implementation](https://github.com/prathamsingh404/Agent-ledger/blob/c11e93c104eec54d69e8dc470fba426bee1a4806/src/agentledger/dispatch.py) give external effects a separate path.

1. The task ID becomes the workflow ID. The approved action is evaluated without executing. The workflow stores its preflight decision ID and action digest. AgentLedger pauses for an independent operator decision.
2. On recovery the trusted host supplies the credentials and original arguments again. The provider checks the recorded action identity and uses the operation and step fingerprint to derive a stable request ID. Every send passes through a fresh Gate call.
3. On success the workflow stores the real authorization ID as its receipt, plus the policy, decision event and completion event identifiers. Inspect both `gate.receipt(admin, key)` and `gate.receipt(admin, key, "outcome")` for the corresponding decision and effect.
4. A missed response switches the reconcile contract to lookup. The provider checks the committed gate index, the recorded action and successful completion. Missing evidence leaves the workflow blocked. Reconciliation can append authentication events but never calls a tool.

## Checkpoint CG-017

**Objective and requirements** · Section 25, recovery and authorization correlation. See [provider](gated_provider.py) and [tests](test_recovery.py). Source contracts are linked above.

**Checks** · Run the isolated pytest command above and `uv run --locked ruff check examples/agentledger`. **PASS for the scoped example.** All eight cases passed on the tested revision and Ruff reported no errors. Tests check independent outbox contents, budget consumption, journal integrity and workflow events. A further check inspects the workflow database for accidental persistence of credentials, message text and grant or approval IDs.

**Observed behavior** · Revocation, approval expiry and policy replacement each prevented dispatch despite the earlier allow result. Recovery of a lost response after a real commit produced one outbox item, one dispatch and one lookup. When a timeout was injected before arrival, lookup found nothing and the run stayed blocked. Reopening already completed work did not repeat it. A substituted task or payload failed the binding checks.

**Security and limits** · Trusted single-host example. The host has administrator access for receipt inspection, plus a separate agent credential. Keep both outside the workflow journal. The example depends on the current action digest format and private duplicate index. It uses a test clock for approval expiry and explicit timeout injection for lost responses. Process death, hostile storage, restored backups, multi-provider coordination, production delivery and external audit anchoring remain untested. A successful local send says nothing about delivery to an external recipient.

**Next action** · Replace the privileged index read with a supported narrowly scoped reconciliation API before widening deployment.
