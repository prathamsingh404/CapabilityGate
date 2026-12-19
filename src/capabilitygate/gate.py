import time

from pydantic import ValidationError

from .approvals import change, consent, pending
from .audit import Evidence
from .flow import join, record
from .grants import READS, chain
from .policy import Action, Decision, decide, validate
from .storage import digest, uid


def facts(t, a):
    family, error = chain(t, a.grant)
    read = a.tool in READS
    row = t.get(a.tool, a.resource, {}) if read else {}
    size = 12 if a.tool == "http.get" else row.get("size", len(a.text.encode()))
    g = family[0] if family else {}
    if not t.get("registry", a.tool, {"enabled": True})["enabled"]:
        error = "DISABLED"
    elif read == bool(a.text):
        error = "ARGUMENT"
    elif not error:
        if g["subject"] != t.actor:
            error = "SUBJECT"
        elif g["task"] != a.task:
            error = "TASK"
        elif g["tool"] != a.tool:
            error = "TOOL"
        elif a.resource not in g["resources"]:
            error = "RESOURCE"
        elif read and a.tool != "http.get" and not row:
            error = "ABSENT"
        elif any(x["calls"] >= x["max_calls"] or x["used"] + size > x["max_bytes"] for x in family):
            error = "BUDGET"

    return family, {
        "tool": a.tool,
        "resource": a.resource,
        "task": a.task,
        "grant": a.grant,
        "failure": error,
        "size": size,
        "label": row.get("label", 0),
        "integrity": row.get("integrity", "UNKNOWN"),
        "version": row.get("version"),
        "requires": g.get("approval", False),
        "approved": False,
        "budgets": [
            [x["id"], x["calls"], x["used"], x["max_calls"], x["max_bytes"]] for x in family
        ],
    }


class Gate(Evidence):
    opa = None

    def call(self, token, request, *, evaluate=False):
        start = time.perf_counter_ns()
        with self.tx(token, ("agent", "service")) as t:
            key = uid()
            v = t.get("config", "active")
            policy = t.get("policy", v)
            snapshot = None
            action_hash = None
            approval = None
            family = []
            try:
                a = Action.model_validate(request)
                family, snapshot = facts(t, a)
                join(t, a, snapshot)
                action_hash = digest(
                    [
                        t.tenant,
                        t.actor,
                        v,
                        a.model_dump(exclude={"approval", "request_id"}),
                        snapshot,
                    ]
                )
                if a.request_id and t.get("seen", t.actor + a.request_id):
                    snapshot["failure"] = "DUPLICATE"
                if (
                    not policy
                    or not policy["active"]
                    or digest(policy["rules"]) != policy["digest"]
                ):
                    raise RuntimeError("Policy unavailable")
                p = validate(policy["rules"])
                if a.approval:
                    approval = a.approval
                    if not consent(t, a, snapshot, v, action_hash, evaluate):
                        snapshot["failure"] = "APPROVAL_INVALID"
                outcome, reason = decide(p, snapshot)
                if self.opa is not None:
                    from .opa import check

                    if check(self.opa, p, [snapshot]) != [outcome]:
                        raise RuntimeError("Inconsistent policy")
                if outcome == "REQUIRE_APPROVAL" and not evaluate:
                    approval = pending(t, a, snapshot, v, action_hash)
            except (ValidationError, UnicodeError):
                outcome, reason = "DENY", "SCHEMA"
            except Exception:  # noqa: BLE001 - boundary fails closed
                outcome, reason = "ERROR", "EVALUATION"
            duration = (time.perf_counter_ns() - start) // 1000
            event = t.event(
                "decision",
                decision=key,
                outcome=outcome,
                reason=reason,
                action=action_hash,
                policy=v,
                snapshot=digest(snapshot),
                approval=approval,
            )
            t.put(
                "decision",
                key,
                {
                    "id": key,
                    "actor": t.actor,
                    "tenant": t.tenant,
                    "time": t.now,
                    "action": action_hash,
                    "policy": v,
                    "policy_digest": policy and policy["digest"],
                    "snapshot": snapshot,
                    "matched": [g["id"] for g in family]
                    if snapshot and not snapshot["failure"]
                    else [],
                    "outcome": outcome,
                    "reason": reason,
                    "approval": approval,
                    "event": event["id"],
                    "duration_us": duration,
                    "evaluate": evaluate,
                },
            )
            t.event("evidence", decision=key, receipt=digest(t.get("decision", key)))
            execution = "NOT_DISPATCHED"
            output = None
            if outcome == "ALLOW" and not evaluate:
                if a.approval:
                    change(t, t.get("approval", a.approval), "CONSUMED")
                if a.request_id:
                    t.put("seen", t.actor + a.request_id, key)
                for g in family:
                    t.put(
                        "grant",
                        g["id"],
                        dict(g, calls=g["calls"] + 1, used=g["used"] + snapshot["size"]),
                    )
                t.event("dispatch", decision=key)
                t.db.execute("SAVEPOINT adapter")
                try:
                    output = self._dispatch(t, a, snapshot)
                    if (
                        type(output) is not str
                        or len(output.encode()) > 4096
                        or (a.tool in READS and len(output.encode()) != snapshot["size"])
                    ):
                        raise ValueError("Adapter output")
                    record(t, a, snapshot, key)
                    execution = "SUCCEEDED"
                except Exception:  # noqa: BLE001 - boundary fails closed
                    t.db.execute("ROLLBACK TO adapter")
                    output = None
                    execution = "OUTCOME_UNKNOWN" if a.tool == "http.get" else "FAILED"
                t.db.execute("RELEASE adapter")
                receipt = t.event("completion", decision=key, execution=execution)
                t.put("outcome", key, receipt)
            return Decision(
                id=key,
                outcome=outcome,
                reason=reason,
                approval=approval,
                policy=v,
                duration_us=duration,
                execution=execution,
                output=output,
            )
