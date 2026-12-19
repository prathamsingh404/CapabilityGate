"""One trusted AgentLedger provider, one immutable synthetic email action per run."""

from pathlib import Path

from agentledger.effects import Rejected, operation
from agentledger.engine import plan, step
from agentledger.identity import digest as ledger_digest
from agentledger.workloads import publish

from capabilitygate import Gate
from capabilitygate.policy import Action
from capabilitygate.storage import digest


class GateProvider:
    """Use AgentLedger's reconcile contract. Never send from lookup."""

    def __init__(self, gate: Gate, admin: str, agent: str, action: dict, preflight: str):
        self.gate = gate
        self.admin = admin
        self.agent = agent
        self.action = Action.model_validate(action)
        if self.action.tool != "email.send" or self.action.request_id is not None:
            raise ValueError("Expected synthetic email without an assigned request ID")
        self.run = self.action.task
        with gate.tx(agent, ("agent",)) as tx:
            self.actor, self.tenant = tx.actor, tx.tenant
        before = gate.receipt(admin, preflight)
        if not (
            before["evaluate"]
            and before["actor"] == self.actor
            and before["outcome"] == "ALLOW"
            and self.matches(before)
        ):
            raise ValueError("Preflight must describe this operation")
        # This is a durable reference only. Approval and credentials stay outside the plan.
        self.reference = {"preflight": preflight, "task": self.run, "action": before["action"]}
        self.operation = operation(self.run, "publish")
        publication = publish(self.reference, "reconcile", attempts=2, approval=3600)
        self.plan = plan(step("proposal", arg=self.reference), publication)
        self.fp = ledger_digest([publication, self.reference])
        self.request_id = digest(["agentledger-v1", self.operation, self.fp])
        self.identity = digest(
            ["capabilitygate-v1", str(Path(gate.path).resolve()), self.tenant, self.actor, self.fp]
        )

    def matches(self, decision):
        # Gate hashes the snapshot *before* recording the approval check.
        facts = dict(decision["snapshot"], approved=False)
        expected = digest(
            [
                self.tenant,
                self.actor,
                decision["policy"],
                self.action.model_dump(exclude={"approval", "request_id"}),
                facts,
            ]
        )
        return (
            decision["action"] == expected
            and decision["tenant"] == self.tenant
            and decision["actor"] == self.actor
            and decision["approval"] == self.action.approval
        )

    def send(self, op, fp, key, arg, attempt, ttl, deadline):
        if (
            op != self.operation
            or fp != self.fp
            or arg != self.reference
            or any(value is not None for value in (key, ttl, deadline))
        ):
            raise Rejected("Mismatched workflow operation")
        # Every fresh dispatch consults the current policy, grant state and approval.
        result = self.gate.call(
            self.agent, self.action.model_dump() | {"request_id": self.request_id}
        )
        if result.execution == "NOT_DISPATCHED" and result.reason != "DUPLICATE":
            raise Rejected(result.id)
        if result.execution != "SUCCEEDED":
            raise RuntimeError("Reconcile before proceeding")
        receipt = self.lookup(op, fp)
        if not receipt or receipt["receipt"] != result.id:
            raise RuntimeError("Missing committed evidence")
        return receipt

    def lookup(self, op, fp):
        if op != self.operation or fp != self.fp:
            return None
        # Privileged host reads the duplicate-prevention index committed with dispatch.
        with self.gate.tx(self.admin) as tx:
            if tx.tenant != self.tenant:
                return None
            decision_id = tx.get("seen", self.actor + self.request_id)
        if not decision_id:
            return None
        decision = self.gate.receipt(self.admin, decision_id)
        completion = self.gate.receipt(self.admin, decision_id, "outcome")
        if (
            decision["evaluate"]
            or decision["outcome"] != "ALLOW"
            or not self.matches(decision)
            or completion["decision"] != decision_id
            or completion["execution"] != "SUCCEEDED"
        ):
            return None
        return {
            "op": op,
            "fp": fp,
            "receipt": decision_id,
            "event": decision["event"],
            "completion": completion["id"],
            "policy": decision["policy"],
        }
