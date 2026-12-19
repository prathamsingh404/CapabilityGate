"""Operator commands for a private local directory."""

import json
import os
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import typer

from .gate import Gate
from .policy import decide, validate
from .replay import export
from .replay import replay as compare

app = typer.Typer(
    no_args_is_help=True,
    pretty_exceptions_enable=False,
    help="Local synthetic gateway. Set CG_DB and CG_TOKEN.",
)
principal, grant, policy, approval, audit = [typer.Typer(no_args_is_help=True) for _ in range(5)]
for group, name in zip(
    [principal, grant, policy, approval, audit],
    ["principal", "grant", "policy", "approval", "audit"],
    strict=True,
):
    app.add_typer(group, name=name, help="Manage " + name + " records.")


def db():
    return Path(os.getenv("CG_DB", "gate.db"))


def gate():
    return Gate(db())


def token():
    key = os.getenv("CG_TOKEN")
    if not key:
        raise PermissionError("Set CG_TOKEN")
    return key


def show(obj):
    typer.echo(json.dumps(obj, indent=2))


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


@app.command()
def init(tenant: str):
    """Bootstrap a new tenant and print its private admin token once."""
    show({"token": gate().init(tenant)})


@app.command()
def doctor():
    """Display storage and interpreter information."""
    import sys

    show(
        {
            "database": str(db()),
            "exists": db().exists(),
            "sqlite": sqlite3.sqlite_version,
            "python": sys.version,
        }
    )


@app.command()
def serve(port: int = 8080):
    """Serve API and optional dashboard on IPv4 loopback."""
    import uvicorn

    from .api import create_app

    uvicorn.run(
        create_app(gate(), "dashboard/dist", "results/performance/summary.json"),
        host="127.0.0.1",
        port=port,
        access_log=False,
    )


@principal.command()
def create(role: str, name: str, ttl: int = 3600):
    """Create an identity and print the one-time session secret."""
    user, key = gate().create(token(), role, name, ttl)
    show({"id": user, "token": key})


@principal.command()
def suspend(subject: str):
    """Suspend a principal permanently."""
    gate().suspend(token(), subject)
    show({"suspended": subject})


def listing(kind):
    def display():
        show(gate().records(token(), kind))

    return display


for group, kind in [
    (principal, "principal"),
    (grant, "grant"),
    (approval, "approval"),
    (policy, "policy"),
]:
    group.command("list", help="List visible " + kind + " records.")(listing(kind))


@grant.command()
def issue(subject: str, file: Path, parent: str | None = None):
    """Issue or delegate a scope from JSON."""
    show({"grant": gate().issue(token(), subject, load(file), parent)})


@grant.command()
def revoke(key: str):
    """Revoke a grant and implicitly disable descendants."""
    gate().revoke(token(), key)
    show({"revoked": key})


@app.command()
def register(tool: str, enabled: bool = True):
    """Enable or disable a built-in adapter."""
    gate().register(token(), tool, enabled)
    show({"tool": tool, "enabled": enabled})


@app.command()
def seed(resource: str, text: str, label: int = 0, file: bool = False):
    """Create a fictitious database record or workspace file."""
    gate().seed(token(), resource, text, label, file)
    show({"resource": resource})


@policy.command("validate")
def check_policy(file: Path):
    """Check a JSON policy without activation."""
    show(validate(load(file)).model_dump())


@policy.command("test")
def test_policy(file: Path, cases: Path):
    """Check expected outcomes against synthetic fact objects."""
    p = validate(load(file))
    tests = load(cases)
    outcomes = [decide(p, c["facts"])[0] == c["expected"] for c in tests]
    show(outcomes)
    if not outcomes or not all(outcomes):
        raise typer.Exit(1)


@policy.command()
def activate(file: Path):
    """Activate a new restrictive policy version."""
    show({"version": gate().activate(token(), load(file))})


@policy.command()
def rollback(version: str):
    """Restore a historical policy as a fresh version."""
    show({"version": gate().activate(token(), rollback=version)})


@policy.command()
def diff(original: Path, candidate: Path):
    """Show changed normalized policy fields."""
    left, right = [validate(load(x)).model_dump() for x in (original, candidate)]
    show({k: [v, right[k]] for k, v in left.items() if v != right[k]})


@app.command()
def evaluate(file: Path, execute: bool = False):
    """Inspect a request. Only --execute permits dispatch or approval creation."""
    result = gate().call(token(), load(file), evaluate=not execute)
    show(result.model_dump())
    if result.outcome != "ALLOW" or (execute and result.execution != "SUCCEEDED"):
        raise typer.Exit(3)


@approval.command("inspect")
def inspect_approval(key: str):
    """Inspect a redacted approval."""
    show(next(r for r in gate().records(token(), "approval") if r["id"] == key))


@approval.command()
def resolve(key: str, state: str):
    """Set APPROVED, REJECTED or CANCELLED with the appropriate role."""
    show(gate().resolve(token(), key, state))


@audit.command("inspect")
def journal():
    """Print journal events."""
    show(gate().audit(token())["events"])


@audit.command()
def verify(anchor: Path | None = None):
    """Verify chain and optional external checkpoint JSON."""
    report = gate().audit(token(), load(anchor) if anchor else None)
    report.pop("events")
    show(report)
    if not report["valid"]:
        raise typer.Exit(1)


@app.command()
def replay(candidate: Path | None = None, mode: str = "B", out: Path = Path(".cg/replay")):
    """Export inspection (A), fixed (B) or budget (C) comparison."""
    g = gate()
    if not g.audit(token())["valid"]:
        raise PermissionError("Corrupt journal")
    result = compare(g.records(token(), "decision"), load(candidate) if candidate else None, mode)
    export(result, out)
    show({k: v for k, v in result.items() if k != "rows"})


@app.command()
def benchmark(n: int = 1000, agents: int = 50, out: Path = Path(".cg/run")):
    """Run disposable storage benchmark and save raw evidence."""
    from .benchmark import run

    show(run(out, n, agents))


@app.command()
def report(directory: Path = Path(".cg/run")):
    """Read a saved benchmark summary and manifest."""
    show({k: load(directory / (k + ".json")) for k in ("manifest", "summary")})


@app.command()
def demo(persist: bool = False):
    """Run five synthetic actions. --persist initializes demo and prints its admin secret."""
    from .demo import demo as execute

    with TemporaryDirectory() as tmp:
        secret, report = execute(db() if persist else Path(tmp) / "test.db")
        if persist:
            report["token"] = secret
        show(report)


def main():
    try:
        app()
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error, StopIteration) as error:
        typer.echo(
            "Command rejected: " + type(error).__name__ + ". Check role, inputs and local storage.",
            err=True,
        )
        raise SystemExit(2) from None
