import pytest

from capabilitygate import Gate
from capabilitygate.grants import TOOLS


@pytest.fixture
def env(tmp_path):
    g = Gate(tmp_path / "gate.db")
    a = g.init("blue")
    u, k = g.create(a, "agent", "worker")
    g.activate(a, {"allow": list(TOOLS)})
    g.seed(a, "record", "safe")
    return g, a, u, k


def request(g, a, u, tool="database.read", **changes):
    spec = {"tool": tool, "task": "job", "resources": ["record"]} | changes
    cap = g.issue(a, u, spec)
    return {"tool": tool, "task": spec["task"], "grant": cap, "resource": "record"}
