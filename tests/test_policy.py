import pytest

from capabilitygate.policy import Policies, decide, validate


def test_policy(tmp_path):
    g = Policies(tmp_path / "a")
    a = g.init("org")
    _, k = g.create(a, "agent", "a")
    t = "email.send"
    v = g.activate(a, {"allow": [t], "deny": [t]})
    with pytest.raises(PermissionError):
        g.activate(k, {})
    with pytest.raises(ValueError):
        g.activate(a, {"clearance": {"a": 4}})
    g.activate(a, {})
    g.activate(a, rollback=v)
    rows = g.records(a, "policy")
    assert rows[-1]["digest"] == rows[0]["digest"]
    assert decide(validate(rows[-1]["rules"]), {"tool": t, "failure": None}) == ("DENY", "POLICY")
