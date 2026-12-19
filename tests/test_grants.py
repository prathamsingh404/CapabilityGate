import pytest
from hypothesis import given
from hypothesis import strategies as st

from capabilitygate.grants import Grants, Scope, chain, narrower


@given(st.integers(1, 100), st.integers(1, 100))
def test_narrow(x, y):
    s = Scope(task="t", tool="database.read", resources=["a"], max_calls=x)
    assert narrower(s, dict(s.model_dump(), max_calls=y)) == (x <= y)


def test_delegate(tmp_path):
    g = Grants(tmp_path / "g")
    a = g.init("one")
    p, k = g.create(a, "agent", "one")
    q, _ = g.create(a, "agent", "two")
    s = dict(
        task="t",
        tool="database.read",
        resources=["a"],
        delegate=True,
        approval=True,
        expires=int(g.clock()) + 500,
    )
    parent = g.issue(a, p, s)
    for change in [
        dict(resources=["b"]),
        dict(approval=False),
        dict(tool="database.write"),
        dict(expires=s["expires"] + 1),
    ]:
        with pytest.raises(PermissionError):
            g.issue(k, q, s | change, parent)
    child = g.issue(k, q, s, parent)
    g.revoke(a, parent)
    with g.tx(a) as t:
        assert chain(t, child)[1] == "REVOKED"
