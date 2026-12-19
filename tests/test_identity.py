import pytest

from capabilitygate.storage import Store


def test_identity(tmp_path):
    g = Store(tmp_path / "a.db", lambda: 30)
    a = g.init("one")
    b = g.init("two")
    who, key = g.create(a, "agent", "bob")
    assert len(g.records(b, "principal")) == 1
    for bad in (key, "invalid"):
        with pytest.raises(PermissionError):
            g.create(bad, "admin", "bad")
    with pytest.raises(PermissionError):
        g.init("one")
    g.suspend(a, who)
    with pytest.raises(PermissionError), g.tx(key, ("agent",)):
        pass
    g.clock = lambda: 3000000
    with pytest.raises(PermissionError):
        g.records(a, "principal")
    assert key.encode() not in g.path.read_bytes()
