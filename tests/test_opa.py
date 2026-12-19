from conftest import request


def test_unavailable(env, tmp_path):
    g, a, u, k = env
    g.opa = tmp_path / "missing"
    assert g.call(k, request(g, a, u)).outcome == "ERROR"
    assert not g.records(a, "outcome")
