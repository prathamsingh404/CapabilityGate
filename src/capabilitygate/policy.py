from typing import Literal

from pydantic import Field

from .grants import READS, Grants, Tool
from .storage import Id, Strict, digest, require, uid


class Policy(Strict):
    allow: list[Tool] = Field(default_factory=list, max_length=32)
    deny: list[Tool] = Field(default_factory=list, max_length=32)
    approval: list[Tool] = Field(default_factory=list, max_length=32)
    blocked: list[Id] = Field(default_factory=list, max_length=64)
    clearance: dict[Id, int] = Field(default_factory=dict, max_length=64)
    max_size: int = Field(default=4096, ge=0, le=65536)


class Action(Strict):
    tool: Tool
    task: Id
    resource: Id
    grant: Id
    text: str = Field(default="", max_length=4096)
    approval: Id | None = None
    request_id: Id | None = None


class Decision(Strict):
    id: Id
    outcome: Literal["DENY", "ERROR", "ALLOW", "REQUIRE_APPROVAL"]
    reason: str
    execution: Literal["NOT_DISPATCHED", "FAILED", "SUCCEEDED", "OUTCOME_UNKNOWN"] = (
        "NOT_DISPATCHED"
    )
    approval: str | None = None
    output: str | None = None
    policy: str | None = None
    duration_us: int = 0


def validate(data):
    p = Policy.model_validate(data)
    if any(n not in range(4) for n in p.clearance.values()):
        raise ValueError("Invalid clearance")
    return p


def decide(p, f):
    if f["failure"]:
        return "DENY", f["failure"]
    tool = f["tool"]
    if tool not in p.allow or tool in p.deny or f["resource"] in p.blocked:
        return "DENY", "POLICY"
    if f["size"] > p.max_size:
        return "DENY", "SIZE"
    if tool not in READS and f["label"] > p.clearance.get(f["resource"], 0):
        return "DENY", "FLOW"
    if (f["requires"] or tool in p.approval) and not f["approved"]:
        return "REQUIRE_APPROVAL", "CONSENT"
    return "ALLOW", "PERMITTED"


class Policies(Grants):
    def activate(self, token, data=None, rollback=None):
        with self.tx(token) as t:
            if rollback:
                old = t.get("policy", rollback)
                require(old)
                data = old["rules"]
            rules = validate(data).model_dump()
            key = uid()
            parent = t.get("config", "active")
            if parent:
                t.put("policy", parent, dict(t.get("policy", parent), active=False))
            for row in t.items("approval"):
                if row["state"] in ("PENDING", "APPROVED"):
                    t.put("approval", row["id"], dict(row, state="INVALIDATED"))
                    t.event("invalidated", approval=row["id"])
            row = {
                "id": key,
                "parent": parent,
                "rollback": rollback,
                "rules": rules,
                "digest": digest(rules),
                "active": True,
                "valid": True,
                "suite": "tests/test_policy.py",
                "author": t.actor,
                "time": t.now,
            }
            t.put("policy", key, row)
            t.put("config", "active", key)
            t.event(
                "rollback" if rollback else "activate",
                version=key,
                digest=row["digest"],
                source=rollback,
            )
            return key

    def register(self, token, tool: Tool, enabled=True):
        tool = Policy(allow=[tool]).allow[0]
        require(type(enabled) is bool)
        with self.tx(token) as t:
            t.put("registry", tool, {"tool": tool, "enabled": enabled})
            t.event("registry", tool=tool, enabled=enabled)
