import pytest
from conftest import request

from capabilitygate.replay import replay


def test_missing_stays_missing(env):
    g, a, u, k = env
    r = request(g, a, u, max_calls=1, resources=["record", "missing"])
    g.call(k, r)
    d = g.call(k, r | {"resource": "missing"})
    assert d.reason == "ABSENT"
    trace = g.history(a)
    candidate = {"allow": ["database.read"], "blocked": ["record"]}
    assert replay(trace, candidate, "C")["newly_permitted"] == 0
    trace[-1]["snapshot"]["failure"] = "BUDGET"
    assert replay(trace, candidate, "C")["newly_permitted"] == 0


@pytest.mark.parametrize("kind", ["decision", "outcome"])
def test_no_orphans(env, kind):
    g, a, u, k = env
    g.call(k, request(g, a, u))
    checkpoint = g.audit(a)["checkpoint"]
    with g.tx(a) as t:
        t.put(kind, "unwitnessed", t.items(kind)[0])
    assert not g.audit(a, checkpoint)["valid"]
    with pytest.raises(PermissionError):
        g.history(a)
