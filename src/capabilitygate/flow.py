from pydantic import TypeAdapter

from .adapters import Fixtures
from .storage import Id, require, uid


def join(t, a, f):
    inputs = [t.get("context", key, {}) for key in ("actor:" + t.actor, "task:" + a.task)]
    f["parents"] = sorted({x["id"] for x in inputs if x})
    f["label"] = max(f["label"], *(x.get("label", 0) for x in inputs))
    order = ["VERIFIED", "UNKNOWN", "UNTRUSTED"]
    f["integrity"] = max(
        f["integrity"], *(x.get("integrity", "VERIFIED") for x in inputs), key=order.index
    )


def record(t, a, f, key):
    node = {
        "id": uid(),
        "decision": key,
        "actor": t.actor,
        "tenant": t.tenant,
        "task": a.task,
        "resource": a.resource,
        "tool": a.tool,
        "time": t.now,
        "label": f["label"],
        "parents": f["parents"],
        "integrity": f["integrity"],
        "transformation": "context_join",
    }
    t.put("lineage", node["id"], node)
    for context in ("actor:" + t.actor, "task:" + a.task):
        t.put("context", context, node)
    t.event("lineage", node=node["id"], decision=key, label=node["label"])


class Flow(Fixtures):
    def declassify(self, admin, resource, version, label, reason):
        """Release one exact database version. Existing reader contexts stay tainted."""
        TypeAdapter(Id).validate_python(reason)
        with self.tx(admin) as t:
            row = t.get("database.read", resource)
            require(
                row
                and row["version"] == version
                and type(label) is int
                and 0 <= label < row["label"]
            )
            new = uid()
            t.put("database.read", resource, dict(row, label=label, version=new))
            t.event(
                "declassify",
                resource=resource,
                source=version,
                target=new,
                old=row["label"],
                label=label,
                reason=reason,
                policy=t.get("config", "active"),
                authority="admin",
            )
