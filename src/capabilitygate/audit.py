"""Tenant journal inspection and detached verification with caller-owned keys."""

import json

from cryptography.exceptions import InvalidSignature

from .approvals import Approvals
from .storage import digest, encode, require


def seal(body, key):
    return {"body": body, "signature": key.sign(encode(body).encode()).hex()}


def verify_signature(envelope, public_key):
    try:
        public_key.verify(bytes.fromhex(envelope["signature"]), encode(envelope["body"]).encode())
        return True
    except (ValueError, KeyError, TypeError, InvalidSignature):
        return False


def inspect(t, anchor=None):
    prev = ""
    events = []
    valid = anchor is None
    rows = t.db.execute(
        "SELECT seq,body,hash FROM journal WHERE tenant=? ORDER BY seq", (t.tenant,)
    )
    for number, (seq, raw, checksum) in enumerate(rows, 1):
        e = json.loads(raw)
        if (
            seq != number
            or e["seq"] != number
            or e["tenant"] != t.tenant
            or e["prev"] != prev
            or checksum != digest(e)
        ):
            return events, False
        if e["kind"] == "evidence" and digest(t.get("decision", e["decision"])) != e["receipt"]:
            return events, False
        if e["kind"] == "completion" and t.get("outcome", e["decision"]) != e:
            return events, False
        if anchor == {"tenant": t.tenant, "seq": seq, "head": checksum}:
            valid = True
        prev = checksum
        events.append(e)
    for kind, event in (("decision", "evidence"), ("outcome", "completion")):
        ordered = [e["decision"] for e in events if e["kind"] == event]
        stored = [
            r[0]
            for r in t.db.execute(
                "SELECT id FROM objects WHERE tenant=? AND kind=? ORDER BY rowid", (t.tenant, kind)
            )
        ]
        if stored != ordered:
            return events, False
    return events, valid


class Evidence(Approvals):
    def history(self, token, anchor=None):
        """Verify and capture ordered decision rows under a single writer lock."""
        with self.tx(token) as t:
            _, valid = inspect(t, anchor)
            t.event("verification", valid=valid)
            if not valid:
                t.db.commit()
                raise PermissionError("Invalid evidence")
            return t.items("decision")

    def audit(self, token, anchor=None):
        with self.tx(token) as t:
            try:
                events, valid = inspect(t, anchor)
            except (KeyError, ValueError, TypeError):
                events, valid = [], False
            checkpoint = (
                {"tenant": t.tenant, "seq": len(events), "head": digest(events[-1])}
                if valid and events
                else None
            )
            t.event("verification", valid=valid)
            return {"valid": valid, "checkpoint": checkpoint, "events": events}

    def receipt(self, token, key, kind="decision", signer=None):
        with self.tx(token) as t:
            require(kind in ("decision", "outcome"))
            body = t.get(kind, key)
            events, valid = inspect(t)
            require(
                valid
                and body
                and any(
                    e["kind"] == ("evidence" if kind == "decision" else "completion")
                    and e["decision"] == key
                    for e in events
                )
            )
            return seal(body, signer) if signer else body
