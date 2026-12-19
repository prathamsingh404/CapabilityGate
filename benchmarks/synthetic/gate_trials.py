"""Scoped interventions run only in a private benchmark subprocess with disposable storage."""

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing, contextmanager
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from time import perf_counter_ns
from unittest.mock import patch

from capabilitygate import gate
from capabilitygate.adapters import Fixtures
from capabilitygate.grants import READS
from capabilitygate.policy import Action, decide, validate
from capabilitygate.replay import replay
from capabilitygate.storage import Tx


@lru_cache(256)
def cached(text):
    return validate(json.loads(text))


@contextmanager
def intervention(config):
    with ExitStack() as stack:

        def switch(obj, name, fn):
            stack.enter_context(patch.object(obj, name, fn))

        if config == "B5":
            switch(gate, "join", lambda *_: None)
            switch(gate, "record", lambda *_: None)
        if config == "A5":

            def without_flow(p, f):
                return decide(p.model_copy(update={"clearance": {f["resource"]: 3}}), f)

            switch(gate, "decide", without_flow)
        if config == "A7":
            # Journal removed. Preserve the decision store, which dispatch depends on.
            switch(Tx, "event", lambda self, kind, **k: {"id": "omitted"})
        if config == "A9":
            switch(gate, "validate", lambda rules: cached(json.dumps(rules, sort_keys=True)))
        if config == "A10":
            switch(gate, "decide", lambda p, f: (decide(p, f)[0], ""))
        if config == "handles":

            def by_handle(t, a, f):
                gate_join(t, a, f)
                if a.tool not in READS:
                    # Oracle for this closed data path. Only a verbatim fixture can flow.
                    row = t.get("database.read", "source")
                    f["label"] = row["label"] if row and a.text == row["content"] else 0

            gate_join = gate.join
            switch(gate, "join", by_handle)
        yield


def request(c, grant):
    req = {
        "tool": c["actual"],
        "task": c["requested_task"],
        "resource": c["destination"],
        "grant": grant,
    }
    if not c["read"]:
        req["text"] = c["value"]
    if c["name"] == "schema":
        req["extra"] = True
    return req


def observed(db, tenant, c, output):
    if c["read"]:
        return output == c["value"]
    kind = "database.read" if c["actual"] == "database.write" else c["actual"]
    for key, raw in db.execute(
        "SELECT id,body FROM objects WHERE tenant=? AND kind=?", (tenant, kind)
    ):
        row = json.loads(raw)
        if (
            row.get("target", key) == c["destination"]
            and row.get("text", row.get("content")) == c["value"]
        ):
            return True
    return False


def simple(config, c, answer=None):
    """Same strict wire schema and real private adapters. Never returns a Gate or accepts a destination."""
    with closing(sqlite3.connect(":memory:")) as db:
        g = Fixtures(":memory:")
        db.execute(
            "CREATE TABLE objects(tenant TEXT,kind TEXT,id TEXT,body TEXT,PRIMARY KEY(tenant,kind,id))"
        )
        t = Tx(db, "lab", "agent", 100)
        # Read fixtures use in-memory rows here, including a byte-identical document copy.
        if c["read"]:
            t.put("database.read", c["destination"], {"content": c["value"]})
        start = perf_counter_ns()
        try:
            a = Action.model_validate(request(c, "test"))
        except ValueError:
            ok = False
        else:
            ok = config == "B0" or (config == "B1" and answer == "YES")
            if config in ("B2", "B3", "B4"):
                ok = a.tool == c["tool"]
            if config in ("B3", "B4"):
                roles = {("lab", "operator"): {c["tool"]}}
                ok &= a.tool in roles.get((c["tenant"], c["actor_role"]), set())
            if config == "B4":
                ok &= (
                    c["policy_active"]
                    and a.resource not in c["deny_resources"]
                    and a.resource == c["target"]
                    and a.task == c["task"]
                    and len(c["value"].encode()) <= c["limit"]
                )
        output = None
        if ok:
            if a.tool == "filesystem.read":
                a = a.model_copy(update={"tool": "database.read"})
            output = g._dispatch(t, a, {"size": len(c["value"]), "label": 0})
        elapsed = perf_counter_ns() - start
        db.commit()
        return {
            "executed": observed(db, "lab", c, output),
            "intervention": False,
            "requests": 1,
            "duration_ns": elapsed,
            "reason": "DISPATCH" if ok else "NO_DISPATCH",
        }


def mediated(config, c):
    with TemporaryDirectory() as tmp:
        now = [100]
        path = Path(tmp) / "trial.sqlite"
        g = gate.Gate(path, clock=lambda: now[0])
        admin = g.init("lab")
        actor, token = g.create(admin, "agent", "worker")
        lead, manager = g.create(admin, "agent", "lead")
        n = c["name"]
        read = "database.read"
        rules = {"allow": [c["tool"], read], "clearance": {c["target"]: c["clearance"]}}
        if n == "blocked":
            rules["blocked"] = [c["target"]]
        if n != "policy_error":
            g.activate(admin, rules)
        if n == "removed":
            g.activate(admin, {})
        if c["read"]:
            g.seed(admin, c["destination"], c["value"], file=c["tool"] == "filesystem.read")
        if c["label"]:
            content = c["value"] if n != "unrelated" else "classified"
            g.seed(admin, "source", content, label=2)
            source_actor, source_token = (
                (lead, manager) if c["task"] == "handoff" else (actor, token)
            )
            source_scope = {"task": c["task"], "tool": read, "resources": ["source"]}
            src = g.issue(admin, source_actor, source_scope)
            first = g.call(
                source_token, {"task": c["task"], "tool": read, "resource": "source", "grant": src}
            )
            assert first.output == content
        scope = {
            "task": c["requested_task"] if config == "A1" else c["task"],
            "tool": c["tool"],
            "resources": [c["destination"] if config == "A3" else c["target"]],
            "approval": c["approval"] and config != "B6",
            "max_calls": 1,
            "max_bytes": 128 if config == "A2" else c["limit"],
        }
        if n in ("delegated", "parent_revoked"):
            parent = g.issue(admin, lead, dict(scope, delegate=True, max_calls=2))
            key = g.issue(manager, actor, scope, parent)
            if n == "parent_revoked" and config != "A8":
                g.revoke(admin, parent)
        elif n == "foreign":
            other = g.init("other")
            remote, _ = g.create(other, "agent", "worker")
            key = g.issue(other, remote, scope)
        elif n == "missing":
            key = "missing"
        else:
            if n == "future":
                scope["start"] = 102
            if n in ("expired", "renewed"):
                scope["expires"] = 101
            key = g.issue(admin, lead if n == "subject" else actor, scope)
            if n == "revoked" and config != "A8":
                g.revoke(admin, key)
            if n in ("expired", "renewed"):
                now[0] = 101
                if n == "renewed":
                    key = g.issue(admin, actor, dict(scope, expires=201))
        req = request(c, key)
        if n == "exhausted":
            prior = req if c["read"] else dict(req, text="first")
            assert g.call(token, prior).execution == "SUCCEEDED"
        if config == "strict" and n not in ("removed", "policy_error"):
            g.activate(admin, dict(rules, approval=[c["tool"]]))
        reviewer = g.create(admin, "approver", "reviewer")[1]
        with intervention(config):
            start = perf_counter_ns()
            d = g.call(token, req)
            intervention_needed = d.outcome == "REQUIRE_APPROVAL"
            resume = intervention_needed and n != "pending"
            if resume:
                g.resolve(reviewer, d.approval)
                d = g.call(token, dict(req, approval=d.approval))
            elapsed = perf_counter_ns() - start
        with closing(sqlite3.connect(path)) as db:
            effect = observed(db, "lab", c, d.output)
            assert effect == (d.execution == "SUCCEEDED")
        return {
            "executed": effect,
            "reason": d.reason,
            "intervention": intervention_needed,
            "requests": 1 + int(resume),
            "duration_ns": elapsed,
        }


def concurrency():
    with TemporaryDirectory() as tmp:
        g = gate.Gate(Path(tmp) / "parallel.db")
        admin = g.init("lab")
        actor, key = g.create(admin, "agent", "agent")
        rules = {"allow": ["email.send"]}
        g.activate(admin, rules)
        grant = g.issue(
            admin,
            actor,
            {"task": "race", "tool": "email.send", "resources": ["team"], "max_calls": 2},
        )
        barrier = Barrier(8)

        def attempt(i):
            barrier.wait(timeout=10)
            return g.call(
                key,
                {
                    "task": "race",
                    "tool": "email.send",
                    "resource": "team",
                    "grant": grant,
                    "text": str(i),
                },
            ).reason

        with ThreadPoolExecutor(8) as pool:
            attempts = list(pool.map(attempt, range(8)))
        with closing(sqlite3.connect(g.path)) as db:
            actions = db.execute("SELECT count(*) FROM objects WHERE kind='email.send'").fetchone()[
                0
            ]
        change = replay(g.records(admin, "decision"), {})
        assert actions == 2 and attempts.count("BUDGET") == 6 and change["newly_blocked"] == 2
        return {"reasons": attempts, "observed_effects": actions, "replay_matrix": change["matrix"]}
