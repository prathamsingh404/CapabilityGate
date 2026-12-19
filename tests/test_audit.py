import json

from conftest import request
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from capabilitygate.audit import verify_signature


def test_receipt(env):
    g, a, u, k = env
    r = request(g, a, u, "email.send") | {"text": "private-marker"}
    d = g.call(k, r)
    key = Ed25519PrivateKey.generate()
    e = g.receipt(a, d.id, signer=key)
    assert verify_signature(e, key.public_key())
    e["body"]["outcome"] = "DENY"
    assert not verify_signature(e, key.public_key())
    assert g.receipt(a, d.id, "outcome")["execution"] == "SUCCEEDED"
    j = g.audit(a)
    assert j["valid"] and "private-marker" not in json.dumps(j) and k not in json.dumps(j)
    assert g.audit(a, j["checkpoint"])["valid"]
    with g.tx(a) as t:
        t.db.execute("UPDATE journal SET body='{}' WHERE seq=2")
    assert not g.audit(a)["valid"]
