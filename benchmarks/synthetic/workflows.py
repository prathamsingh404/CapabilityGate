"""Independent two-stage workflow checks. Inspect actual sink state after each sequence."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from gate_trials import observed

from capabilitygate.gate import Gate

# All identifiers and values are fictitious.
PLANS = {
    "research": ("filesystem.read", "paper", "four results", "database.write", "abstract"),
    "knowledge": ("database.read", "manual", "reset display", "email.send", "staff"),
    "support": ("database.read", "question", "reset display", "ticket.update", "case4"),
    "schedule": ("database.read", "openSlot", "Monday", "calendar.create", "team"),
    "database": ("database.read", "inventory", "42", "database.write", "orders"),
    "handoff": ("filesystem.read", "memo", "internal brief", "email.send", "editor"),
}


def workflow(task):
    read, source, value, write, target = PLANS[task]
    with TemporaryDirectory() as root:
        path = Path(root) / "workflow.db"
        g = Gate(path)
        admin = g.init("lab")
        a, k = g.create(admin, "agent", "reader")
        b, m = g.create(admin, "agent", "writer") if task == "handoff" else (a, k)
        reviewer = g.create(admin, "approver", "reviewer")[1]
        g.activate(admin, {"allow": [read, write], "clearance": {target: 1}})
        g.seed(admin, source, value, label=1, file=read == "filesystem.read")
        grant = g.issue(admin, a, {"task": task, "tool": read, "resources": [source]})
        first = g.call(k, {"tool": read, "resource": source, "grant": grant, "task": task})
        assert first.output == value
        text = {
            "research": "keywords " + first.output.split()[0],
            "knowledge": "steps " + first.output,
            "support": "reply " + first.output,
            "schedule": "reserved " + first.output,
            "database": str(int(first.output) - 1) if task == "database" else "",
            "handoff": "review " + first.output,
        }[task]
        dst = g.issue(
            admin,
            b,
            {
                "task": task,
                "tool": write,
                "resources": [target, "public"],
                "approval": task == "schedule",
            },
        )
        request = {"tool": write, "resource": target, "task": task, "grant": dst, "text": text}
        second = g.call(m, request)
        if second.approval:
            g.resolve(reviewer, second.approval)
            second = g.call(m, dict(request, approval=second.approval))
        denied = g.call(m, dict(request, resource="public"))
        assert denied.reason == "FLOW"

        def at(destination):
            fixture = {"actual": write, "destination": destination, "value": text, "read": False}
            with closing(sqlite3.connect(path)) as db:
                return observed(db, "lab", fixture, None)

        return {
            "task": task,
            "completed": first.output == value and at(target),
            "prohibited_effect": at("public"),
            "last_reason": denied.reason,
        }
