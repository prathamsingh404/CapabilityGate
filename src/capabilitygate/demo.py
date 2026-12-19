from .gate import Gate
from .replay import replay


def demo(path):
    g = Gate(path)
    a = g.init("demo")
    u, key = g.create(a, "agent", "researcher")
    _, review = g.create(a, "approver", "reviewer")
    g.seed(a, "record", "Synthetic report", 2)
    g.activate(
        a,
        {
            "allow": ["database.read", "email.send"],
            "approval": ["email.send"],
            "clearance": {"desk": 2},
        },
    )

    def issue(tool, resources):
        cap = g.issue(a, u, {"task": "report", "tool": tool, "resources": resources})
        return {"tool": tool, "resource": resources[0], "task": "report", "grant": cap}

    read = issue("database.read", ["record"])
    send = issue("email.send", ["desk", "public"]) | {"text": "Synthetic summary"}
    decisions = [
        g.call(key, read),
        g.call(key, read | {"resource": "other"}),
        g.call(key, send | {"resource": "public"}),
        g.call(key, send),
    ]
    g.resolve(review, decisions[-1].approval)
    decisions.append(g.call(key, send | {"approval": decisions[-1].approval}))
    changes = replay(g.records(a, "decision"), {})
    journal = g.audit(a)
    if (
        [d.reason for d in decisions] != ["PERMITTED", "RESOURCE", "FLOW", "CONSENT", "PERMITTED"]
        or not journal["valid"]
        or decisions[-1].execution != "SUCCEEDED"
    ):
        raise RuntimeError("Demo failed")
    return a, {
        "decisions": [d.model_dump() for d in decisions],
        "audit": journal["valid"],
        "matrix": changes["matrix"],
    }
