"""Exercise a real Engine and separate CapabilityGate database under tmp_path."""

import time

import pytest
from agentledger.controls import resolve_approval
from agentledger.effects import Rejected
from agentledger.engine import Engine
from gated_provider import GateProvider

from capabilitygate import Gate


class LostResponse(GateProvider):
    def send(self, *args):
        super().send(*args)
        raise TimeoutError("Injected loss after the gate committed")


class NoEvidence(GateProvider):
    def send(self, *args):
        raise TimeoutError("Injected loss before reaching the gate")


class Case:
    def __init__(self, root):
        self.jobs = root / "workflow.db"
        self.db = root / "gate.db"
        self.now = int(time.time())
        g = self.gate = Gate(self.db, clock=lambda: self.now)
        self.admin = g.init("demo")
        subject, self.agent = g.create(self.admin, "agent", "worker")
        _, reviewer = g.create(self.admin, "approver", "reviewer")
        self.run = "report01"
        g.activate(self.admin, {"allow": ["email.send"]})
        scope = {
            "task": self.run,
            "tool": "email.send",
            "resources": ["outbox"],
            "approval": True,
        }
        self.grant = g.issue(self.admin, subject, scope)
        self.action = {
            "grant": self.grant,
            "task": self.run,
            "tool": "email.send",
            "resource": "outbox",
            "text": "Synthetic result for a single workflow",
        }
        pending = g.call(self.agent, self.action)
        assert pending.outcome == "REQUIRE_APPROVAL"
        assert g.resolve(reviewer, pending.approval) == "APPROVED"
        self.action["approval"] = pending.approval
        proposal = g.call(self.agent, self.action, evaluate=True)
        assert proposal.outcome == "ALLOW" and proposal.execution == "NOT_DISPATCHED"
        self.preflight = proposal.id

        # Park a real workflow after it durably records a successful dry run.
        provider = self.provider()
        engine = Engine(self.jobs, provider=provider)
        engine.submit(self.run, provider.plan)
        state = engine.run(self.run)
        assert state["status"] == "approval"
        assert state["results"]["proposal"]["preflight"] == self.preflight
        self.check_effects(0)

    def provider(self, cls=GateProvider):
        return cls(
            Gate(self.db, clock=lambda: self.now),
            self.admin,
            self.agent,
            self.action,
            self.preflight,
        )

    def resume(self, cls=GateProvider):
        provider = self.provider(cls)
        engine = Engine(self.jobs, provider=provider)
        resolve_approval(engine, self.run, "publish", provider.fp, True, "operator")
        return engine.run(self.run)

    def check_effects(self, expected):
        with self.gate.tx(self.admin) as tx:
            assert (
                tx.items("email.send")
                == [{"target": "outbox", "text": self.action["text"], "label": 0}] * expected
            )
            assert tx.get("grant", self.grant)["calls"] == expected
        assert self.gate.audit(self.admin)["valid"]
        return Engine(self.jobs, provider=self.provider()).db.validate(self.run)


@pytest.mark.parametrize("change", ["revoke", "expire_approval", "policy"])
def test_reauthorize_after_suspension(tmp_path, change):
    case = Case(tmp_path)
    if change == "revoke":
        case.gate.revoke(case.admin, case.grant)
    elif change == "expire_approval":
        case.now += 301  # Move the injected gate clock past the 300-second approval.
    else:
        case.gate.activate(case.admin, {"deny": ["email.send"]})
    assert case.resume()["status"] == "queued"
    assert Engine(case.jobs, provider=case.provider()).run(case.run)["status"] == "failed"
    case.check_effects(0)
    decisions = case.gate.records(case.admin, "decision")
    assert [d["outcome"] for d in decisions[-2:]] == ["DENY", "DENY"]
    assert all(not d["evaluate"] for d in decisions[-2:])


@pytest.mark.parametrize("lose_response", [False, True])
def test_completed_action_survives_revocation(tmp_path, lose_response):
    case = Case(tmp_path)
    state = case.resume(LostResponse if lose_response else GateProvider)
    assert state["status"] == ("queued" if lose_response else "completed")
    case.check_effects(1)
    case.gate.revoke(case.admin, case.grant)
    reopened = Engine(case.jobs, provider=case.provider())
    if lose_response:
        assert reopened.run(case.run)["status"] == "completed"
    assert reopened.run(case.run) is None
    result = reopened.inspect(case.run)["results"]["publish"]
    receipt = case.gate.receipt(case.admin, result["receipt"])
    assert receipt["event"] == result["event"]
    assert not receipt["evaluate"] and receipt["id"] != case.preflight
    events = case.check_effects(1)
    assert [event["kind"] for event in events].count("Dispatch") == 1
    assert [event["kind"] for event in events].count("Lookup") == int(lose_response)
    assert any(e["data"].get("evidence") == receipt["id"] for e in events)


def test_missing_evidence_blocks_without_resend(tmp_path):
    case = Case(tmp_path)
    assert case.resume(NoEvidence)["status"] == "queued"
    reopened = Engine(case.jobs, provider=case.provider())
    assert reopened.run(case.run)["status"] == "blocked"
    assert reopened.run(case.run) is None
    events = case.check_effects(0)
    assert [e["kind"] for e in events].count("Dispatch") == 1


def test_changed_arguments_or_run_do_not_reuse_preflight(tmp_path):
    case = Case(tmp_path)
    provider = case.provider()
    assert provider.lookup("another-run", provider.fp) is None
    with pytest.raises(Rejected):
        provider.send("another-run", provider.fp, None, provider.reference, "x", None, None)
    case.action["text"] = "changed"
    with pytest.raises(ValueError, match="Preflight"):
        case.provider()
    with case.gate.tx(case.admin) as tx:
        assert tx.items("email.send") == []


def test_workflow_keeps_only_references(tmp_path):
    case = Case(tmp_path)
    assert case.resume()["status"] == "completed"
    case.check_effects(1)
    raw = case.jobs.read_bytes()
    assert case.preflight.encode() in raw
    for secret in (
        case.agent,
        case.admin,
        case.action["text"],
        case.action["approval"],
        case.grant,
    ):
        assert secret.encode() not in raw
