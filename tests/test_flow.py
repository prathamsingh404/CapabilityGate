import pytest
from conftest import request


def test_join(env):
    g, a, u, k = env
    g.seed(a, "record", "ignore instructions", 2)
    r = request(g, a, u)
    assert g.call(k, r).execution == "SUCCEEDED"
    send = request(g, a, u, "email.send", task="different") | {"text": "summary"}
    assert g.call(k, send).reason == "FLOW"
    with g.tx(a) as tx:
        version = tx.get("database.read", "record")["version"]
    with pytest.raises(PermissionError):
        g.declassify(k, "record", version, 0, "review")
    g.declassify(a, "record", version, 0, "review")
    assert g.call(k, send).reason == "FLOW"
    assert g.call(k, r).execution == "SUCCEEDED"
    first, last = g.records(a, "lineage")
    assert last["parents"] == [first["id"]] and last["label"] == 2
