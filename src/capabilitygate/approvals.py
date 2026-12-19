from .flow import Flow
from .storage import require, uid


def change(t, row, state):
    t.put("approval", row["id"], dict(row, state=state, resolver=t.actor, updated=t.now))
    t.event("approval", approval=row["id"], state=state)


def consent(t, a, f, version, action, evaluate):
    if a.approval:
        row = t.get("approval", a.approval)
        if not row or row["state"] != "APPROVED" or row["action"] != action:
            return False
        if row["expires"] <= t.now:
            change(t, row, "EXPIRED")
            return False
        if t.get("principal", row["reviewer"])["suspended"]:
            change(t, row, "INVALIDATED")
            return False
        f["approved"] = True
        return True
    return False


def pending(t, a, f, v, action):
    key = uid()
    row = {
        "id": key,
        "actor": t.actor,
        "role": "approver",
        "task": a.task,
        "tool": a.tool,
        "resource": a.resource,
        "size": f["size"],
        "label": f["label"],
        "action": action,
        "policy": v,
        "time": t.now,
        "expires": t.now + 300,
        "reason": "CONSENT",
    }
    change(t, row, "PENDING")
    return key


class Approvals(Flow):
    def resolve(self, token, key, state="APPROVED"):
        with self.tx(token, ("approver", "admin")) as t:
            row = t.get("approval", key)
            require(row and t.actor != row["actor"] and row["state"] == "PENDING")
            role = t.get("principal", t.actor)["role"]
            require(
                (role == "approver" and state in ("APPROVED", "REJECTED"))
                or (role == "admin" and state == "CANCELLED")
            )
            if row["expires"] <= t.now:
                state = "EXPIRED"
            change(t, dict(row, reviewer=t.actor), state)
            return state
