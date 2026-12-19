"""Concrete witnesses for the bounded state transitions, no refinement proof."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from capabilitygate import Gate


@pytest.fixture
def world(tmp_path):
    gate = Gate(tmp_path / "model.db")
    admin = gate.init("tenant")
    subject, token = gate.create(admin, "agent", "worker")
    gate.activate(admin, {"allow": ["database.read"]})
    gate.seed(admin, "a", "first")
    gate.seed(admin, "b", "second")
    return gate, admin, subject, token


def attempts(gate, token, request):
    start = Barrier(3, timeout=10)

    def worker(_):
        start.wait()
        return gate.call(token, request).execution

    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(worker, range(3)))


def test_capability_accounting(world):
    gate, admin, subject, token = world
    sibling, second = gate.create(admin, "agent", "child")
    common = {"task": "task", "tool": "database.read"}
    expiry = 4_102_444_800
    root = gate.issue(
        admin,
        subject,
        dict(common, resources=["a", "b"], max_calls=2, delegate=True, expires=expiry),
    )
    child_scope = dict(common, resources=["a"], max_calls=1, expires=expiry)
    with pytest.raises(PermissionError):
        gate.issue(token, sibling, dict(child_scope, resources=["outside"]), parent=root)
    child = gate.issue(token, sibling, child_scope, parent=root)
    request = dict(common, grant=child, resource="a")
    assert gate.call(second, dict(request, resource="b")).outcome == "DENY"
    assert attempts(gate, second, request).count("SUCCEEDED") == 1
    assert attempts(gate, token, dict(request, grant=root)).count("SUCCEEDED") == 1
    counts = {r["id"]: r["calls"] for r in gate.records(admin, "grant")}
    assert counts == {root: 2, child: 1}


def test_revocation_linearizes_before_dispatch(world):
    gate, admin, subject, token = world
    scope = {"task": "task", "tool": "database.read", "resources": ["a"]}
    root = gate.issue(admin, subject, dict(scope, delegate=True, expires=4_102_444_800))
    child = gate.issue(token, subject, dict(scope, expires=4_102_444_800), parent=root)
    gate.revoke(admin, root)
    request = {"grant": child, "resource": "a", "task": "task", "tool": "database.read"}
    assert attempts(gate, token, request) == ["NOT_DISPATCHED"] * 3


def test_single_consumption_and_rotation(world):
    gate, admin, subject, token = world
    _, reviewer = gate.create(admin, "approver", "reviewer")
    common = {"task": "task", "tool": "database.read"}
    grant = gate.issue(admin, subject, dict(common, resources=["a", "b"], approval=True))
    request = dict(common, grant=grant, resource="a")
    approval = gate.call(token, request).approval
    gate.resolve(reviewer, approval)
    gate.activate(admin, {"allow": ["database.read"]})
    assert gate.call(token, dict(request, approval=approval)).execution == "NOT_DISPATCHED"
    fresh = gate.call(token, request).approval
    gate.resolve(reviewer, fresh)
    approved = dict(request, approval=fresh)
    assert gate.call(token, dict(approved, resource="b")).execution == "NOT_DISPATCHED"
    assert attempts(gate, token, approved).count("SUCCEEDED") == 1
