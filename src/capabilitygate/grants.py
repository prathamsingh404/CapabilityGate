from typing import Literal, get_args

from pydantic import Field

from .storage import Id, Store, Strict, require, uid

Tool = Literal[
    "filesystem.read",
    "database.read",
    "database.write",
    "email.send",
    "http.get",
    "calendar.create",
    "ticket.update",
    "inventory.update",
]
TOOLS = get_args(Tool)
READS = ("database.read", "filesystem.read", "http.get")


class Scope(Strict):
    task: Id
    tool: Tool
    resources: list[Id] = Field(min_length=1, max_length=64)
    max_calls: int = Field(default=10, gt=0, le=100000)
    max_bytes: int = Field(default=65536, gt=0, le=100000000)
    start: int = Field(default=0, ge=0)
    expires: int = Field(default=0, ge=0)
    delegate: bool = False
    approval: bool = False


def chain(t, key):
    result = []
    while key:
        g = t.get("grant", key)
        if not g:
            return [], "MISSING"
        if g["revoked"]:
            return [], "REVOKED"
        if not g["start"] <= t.now < g["expires"]:
            return [], "TIME"
        if t.get("principal", g["subject"])["suspended"]:
            return [], "SUSPENDED"
        result.append(g)
        key = g["parent"]
        if len(result) > 4:
            return [], "DEPTH"
    return result, None


def narrower(c, p):
    return (
        c.task == p["task"]
        and c.tool == p["tool"]
        and set(c.resources) <= set(p["resources"])
        and c.max_calls <= p["max_calls"]
        and c.max_bytes <= p["max_bytes"]
        and c.start >= p["start"]
        and c.expires <= p["expires"]
        and (not p["approval"] or c.approval)
    )


class Grants(Store):
    def issue(self, token, subject, scope, parent=None):
        s = Scope.model_validate(scope)
        with self.tx(token, ("agent", "service") if parent else ("admin",)) as t:
            p = t.get("principal", subject)
            require(p and not p["suspended"] and p["role"] in ("agent", "service"))
            s = s.model_copy(
                update={"start": s.start or t.now, "expires": s.expires or t.now + 3600}
            )
            require(t.now <= s.start < s.expires)
            if parent:
                family, error = chain(t, parent)
                require(
                    not error
                    and len(family) < 4
                    and family[0]["subject"] == t.actor
                    and family[0]["delegate"]
                )
                require(narrower(s, family[0]))
            key = uid()
            t.put(
                "grant",
                key,
                dict(
                    **s.model_dump(),
                    id=key,
                    subject=subject,
                    issuer=t.actor,
                    parent=parent,
                    issued=t.now,
                    revoked=False,
                    calls=0,
                    used=0,
                    policy=t.get("config", "active"),
                ),
            )
            t.event("delegate" if parent else "issue", grant=key, parent=parent, subject=subject)
            return key

    def revoke(self, token, key):
        with self.tx(token) as t:
            g = t.get("grant", key)
            require(g and not g["revoked"])
            t.put("grant", key, dict(g, revoked=True))
            t.event("revoke", grant=key)
