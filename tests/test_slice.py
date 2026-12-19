from concurrent.futures import ThreadPoolExecutor

import pytest
from conftest import request

from capabilitygate.grants import READS, TOOLS


@pytest.mark.parametrize("tool", TOOLS)
def test_tools(env, tool):
    g, a, u, k = env
    g.seed(a, "record", "safe", file=True)
    r = request(g, a, u, tool)
    if tool not in READS:
        r["text"] = "hello"
    assert g.call(k, r | {"resource": "private"}).outcome == "DENY"
    assert not g.records(a, "outcome")
    assert g.call(k, r).execution == "SUCCEEDED"
    g.register(a, tool, False)
    assert g.call(k, r).reason == "DISABLED"


def test_race(env):
    g, a, u, k = env
    r = request(g, a, u, max_calls=1)
    with ThreadPoolExecutor(8) as pool:
        assert (
            sum(d.execution == "SUCCEEDED" for d in pool.map(lambda _: g.call(k, r), range(12)))
            == 1
        )


def test_failures(env, monkeypatch):
    g, a, u, k = env
    r = request(g, a, u)
    for patch in [
        {"tool": "database.write"},
        {"grant": "none"},
        {"task": "x"},
        {"actor": u},
        {"tool": "shell"},
        {"resource": "../bad"},
    ]:
        assert g.call(k, r | patch).outcome == "DENY"
    monkeypatch.setattr(g, "_dispatch", lambda *_: None)
    assert g.call(k, r).execution == "FAILED"
    monkeypatch.setattr("capabilitygate.gate.decide", lambda *_: 1 / 0)
    assert g.call(k, r).outcome == "ERROR"
