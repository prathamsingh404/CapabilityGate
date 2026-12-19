from conftest import request

from capabilitygate.replay import export, replay


def test_replay(env, tmp_path):
    g, a, u, k = env
    r = request(g, a, u, max_calls=1)
    g.activate(a, {})
    g.call(k, r)
    g.call(k, r)
    g.call(k, {})
    trace = g.records(a, "decision")
    p = {"allow": ["database.read"]}
    assert replay(trace, mode="A")["changed"] == 0
    assert replay(trace, p)["newly_permitted"] == 2
    result = replay(trace, p, "C")
    assert result["newly_permitted"] == 1 and result["unreplayable"] == 1
    assert not g.records(a, "outcome")
    export(result, tmp_path)
    assert (tmp_path / "replay.csv").read_text().count("BUDGET") == 1
