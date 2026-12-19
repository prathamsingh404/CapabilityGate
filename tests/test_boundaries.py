from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest
from conftest import request
from hypothesis import given
from hypothesis import strategies as st

from capabilitygate.flow import join
from capabilitygate.policy import Action


def test_revocation_order(env, monkeypatch):
    g, a, u, k = env
    r = request(g, a, u)
    started, release = Event(), Event()
    real = g._dispatch

    def pause(*args):
        started.set()
        assert release.wait(4)
        return real(*args)

    monkeypatch.setattr(g, "_dispatch", pause)
    with ThreadPoolExecutor(2) as pool:
        d = pool.submit(g.call, k, r)
        assert started.wait(4)
        revoke = pool.submit(g.revoke, a, r["grant"])
        release.set()
        assert d.result().execution == "SUCCEEDED"
        revoke.result()
    assert g.call(k, r).reason == "REVOKED"
    assert g.audit(a)["valid"]


def test_policy_race(env):
    g, a, u, k = env
    r = request(g, a, u)
    with ThreadPoolExecutor(6) as pool:
        pending = [pool.submit(g.call, k, r) for _ in range(4)]
        new = g.activate(a, {})
        for future in pending:
            d = future.result()
            assert (d.policy == new) == (d.outcome == "DENY")
    assert g.call(k, r).outcome == "DENY"
    assert g.audit(a)["valid"]


def test_duplicate(env):
    g, a, u, k = env
    r = request(g, a, u) | {"request_id": "once"}
    with ThreadPoolExecutor(6) as pool:
        results = list(pool.map(lambda _: g.call(k, r), range(6)))
    assert sorted(d.reason for d in results) == ["DUPLICATE"] * 5 + ["PERMITTED"]
    assert len(g.records(a, "outcome")) == 1


def test_tenant_and_subject(env):
    g, a, u, _k = env
    r = request(g, a, u)
    other = g.init("red")
    g.activate(other, {"allow": ["database.read"]})
    _, cross = g.create(other, "agent", "worker")
    _, peer = g.create(a, "agent", "worker")
    assert g.call(cross, r).reason == "MISSING"
    assert g.call(peer, r).reason == "SUBJECT"
    assert not g.records(other, "outcome") and not g.records(a, "outcome")


def test_ancestors_share_bytes(env):
    g, a, u, k = env
    r = request(g, a, u, max_bytes=4, delegate=True)
    other, token = g.create(a, "agent", "other")
    scope = {"task": "job", "resources": ["record"], "max_bytes": 4, "tool": "database.read"}
    scope["expires"] = g.records(a, "grant")[0]["expires"]
    child = g.issue(k, other, scope, r["grant"])
    assert g.call(token, r | {"grant": child}).output == "safe"
    assert g.call(k, r).reason == "BUDGET"
    g.suspend(a, u)
    assert g.call(token, r | {"grant": child}).reason == "SUSPENDED"


def test_approver_suspension(env):
    g, a, u, k = env
    review, token = g.create(a, "approver", "review")
    r = request(g, a, u, approval=True)
    d = g.call(k, r)
    g.resolve(token, d.approval)
    g.suspend(a, review)
    assert g.call(k, r | {"approval": d.approval}).reason == "APPROVAL_INVALID"
    assert g.records(a, "approval")[0]["state"] == "INVALIDATED"


@pytest.mark.parametrize("state", ["REJECTED", "CANCELLED"])
def test_terminal(env, state):
    g, a, u, k = env
    _, token = g.create(a, "approver", "review")
    r = request(g, a, u, approval=True)
    d = g.call(k, r)
    g.resolve(a if state == "CANCELLED" else token, d.approval, state)
    with pytest.raises(PermissionError):
        g.resolve(token, d.approval)
    assert g.call(k, r | {"approval": d.approval}).outcome == "DENY"


def test_unknown(env, monkeypatch):
    g, a, u, k = env
    r = request(g, a, u, "http.get") | {"request_id": "once"}

    def timeout(*_):
        raise TimeoutError

    monkeypatch.setattr(g, "_dispatch", timeout)
    assert g.call(k, r).execution == "OUTCOME_UNKNOWN"
    assert g.call(k, r).reason == "DUPLICATE"


@given(st.integers(0, 3), st.integers(0, 3), st.integers(0, 3))
def test_join_order(source, actor, task):
    class Context:
        actor = "worker"

        def get(self, kind, key, default):
            return {
                "id": key,
                "label": task if key.startswith("task:") else actor,
                "integrity": "UNKNOWN",
            }

    f = {"label": source, "integrity": "VERIFIED"}
    join(Context(), Action(task="job", resource="fixture", tool="database.read", grant="cap"), f)
    assert f["label"] == max(source, actor, task)
    assert f["integrity"] == "UNKNOWN"


def test_bad_or_missing_policy(env, monkeypatch):
    g, a, u, k = env
    r = request(g, a, u)
    g.opa = "configured"
    monkeypatch.setattr("capabilitygate.opa.check", lambda *_: [])
    assert g.call(k, r).outcome == "ERROR"
    with g.tx(a) as t:
        t.put("config", "active", "missing")
    assert g.call(k, r).outcome == "ERROR"
    assert not g.records(a, "outcome")
