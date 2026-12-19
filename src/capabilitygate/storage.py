"""One writer serializes all local state transitions including audit appends."""

import hashlib
import json
import secrets
import sqlite3
import time
from contextlib import closing, contextmanager
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints, TypeAdapter

Id = Annotated[str, StringConstraints(strict=True, pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")]
Role = Literal["admin", "human", "agent", "service", "approver"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class Principal(Strict):
    id: Id
    role: Role
    name: Id
    tenant: Id
    created: int
    suspended: bool = False


def uid():
    return secrets.token_hex(16)


def encode(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


def digest(x):
    return hashlib.sha256(encode(x).encode()).hexdigest()


def require(condition):
    if not condition:
        raise PermissionError("Access denied")


class Tx:
    def __init__(self, db, tenant, actor, now):
        self.db, self.tenant, self.actor, self.now = db, tenant, actor, now

    def get(self, kind, key, default=None):
        row = self.db.execute(
            "SELECT body FROM objects WHERE tenant=? AND kind=? AND id=?", (self.tenant, kind, key)
        ).fetchone()
        return json.loads(row[0]) if row else default

    def put(self, kind, key, value):
        self.db.execute(
            "INSERT OR REPLACE INTO objects VALUES(?,?,?,?)",
            (self.tenant, kind, key, encode(value)),
        )

    def items(self, kind):
        return [
            json.loads(r[0])
            for r in self.db.execute(
                "SELECT body FROM objects WHERE tenant=? AND kind=? ORDER BY rowid",
                (self.tenant, kind),
            )
        ]

    def event(self, kind, **fields):
        row = self.db.execute(
            "SELECT seq,hash FROM journal WHERE tenant=? ORDER BY seq DESC LIMIT 1", (self.tenant,)
        ).fetchone()
        seq, prev = row or (0, "")
        body = dict(
            id=uid(),
            seq=seq + 1,
            tenant=self.tenant,
            actor=self.actor,
            time=self.now,
            kind=kind,
            prev=prev,
            **fields,
        )
        self.db.execute(
            "INSERT INTO journal VALUES(?,?,?,?)",
            (self.tenant, seq + 1, encode(body), digest(body)),
        )
        return body


class Store:
    def __init__(self, path, clock=time.time):
        self.path, self.clock = path, clock
        with closing(sqlite3.connect(path)) as db:
            db.executescript("""
            PRAGMA journal_mode=WAL;
            PRAGMA synchronous=FULL;
            CREATE TABLE IF NOT EXISTS objects(tenant TEXT,kind TEXT,id TEXT,body TEXT,PRIMARY KEY(tenant,kind,id));
            CREATE TABLE IF NOT EXISTS sessions(hash TEXT PRIMARY KEY,tenant TEXT,actor TEXT,expiry INTEGER);
            CREATE TABLE IF NOT EXISTS journal(tenant TEXT,seq INTEGER,body TEXT,hash TEXT,PRIMARY KEY(tenant,seq));
            """)

    @contextmanager
    def tx(self, token, roles=("admin",), bootstrap=None):
        with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            now = int(self.clock())
            if bootstrap:
                require(
                    not db.execute("SELECT 1 FROM sessions WHERE tenant=?", (bootstrap,)).fetchone()
                )
                yield Tx(db, bootstrap, "bootstrap", now)
                return
            row = db.execute(
                "SELECT tenant,actor,expiry FROM sessions WHERE hash=?", (digest(token),)
            ).fetchone()
            t = Tx(db, *(row[:2] if row else ("_system", "anonymous")), now)
            p = t.get("principal", t.actor)
            valid = bool(row and row[2] > now and p and not p["suspended"])
            ok = valid and p["role"] in roles
            t.event("authentication", authenticated=valid, authorized=ok)
            if not ok:
                db.commit()
                raise PermissionError("Authentication or role rejected")
            yield t

    def _register(self, t, role, name, ttl):
        require(type(ttl) is int and 0 < ttl <= 86400 * 30)
        p = Principal(id=uid(), role=role, name=name, tenant=t.tenant, created=t.now)
        token = secrets.token_urlsafe(32)
        t.put("principal", p.id, p.model_dump())
        t.db.execute(
            "INSERT INTO sessions VALUES(?,?,?,?)", (digest(token), t.tenant, p.id, t.now + ttl)
        )
        t.event("register", subject=p.id, role=p.role)
        return p.id, token

    def init(self, tenant):
        with self.tx(None, bootstrap=TypeAdapter(Id).validate_python(tenant)) as t:
            return self._register(t, "admin", "owner", 2592000)[1]

    def create(self, admin, role, name, ttl=3600):
        with self.tx(admin) as t:
            return self._register(t, role, name, ttl)

    def suspend(self, admin, subject):
        with self.tx(admin) as t:
            p = t.get("principal", subject)
            require(p and subject != t.actor)
            t.put("principal", subject, dict(p, suspended=True))
            t.event("suspend", subject=subject)

    def records(self, token, kind):
        roles = ("admin", "approver") if kind == "approval" else ("admin",)
        with self.tx(token, roles) as t:
            require(
                kind
                in (
                    "principal",
                    "grant",
                    "policy",
                    "approval",
                    "lineage",
                    "decision",
                    "outcome",
                    "registry",
                )
            )
            return t.items(kind)
