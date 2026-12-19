from concurrent.futures import ThreadPoolExecutor

import pytest
from conftest import request


def test_approval(env):
    g, a, u, k = env
    _, review = g.create(a, "approver", "review")
    r = request(g, a, u, "email.send", approval=True) | {"text": "hello"}
    key = g.call(k, r).approval
    with pytest.raises(PermissionError):
        g.resolve(k, key)
    g.resolve(review, key)
    r.update(approval=key)
    assert g.call(k, r | {"text": "changed"}).outcome == "DENY"
    with ThreadPoolExecutor(4) as pool:
        assert (
            sum(d.execution == "SUCCEEDED" for d in pool.map(lambda _: g.call(k, r), range(6))) == 1
        )
    assert g.records(a, "approval")[0]["state"] == "CONSUMED"


def test_expiry(env):
    g, a, u, k = env
    _, review = g.create(a, "approver", "review")
    r = request(g, a, u, approval=True)
    key = g.call(k, r).approval
    g.resolve(review, key)
    now = g.clock()
    g.clock = lambda: now + 301
    assert g.call(k, r | {"approval": key}).reason == "APPROVAL_INVALID"
    key = g.call(k, r).approval
    g.activate(a, {})
    assert g.records(a, "approval")[-1]["state"] == "INVALIDATED"
