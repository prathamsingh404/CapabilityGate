"""Targeted fixture regression checks."""

from cases import cases
from gate_trials import concurrency, mediated, simple
from workflows import PLANS, workflow


def test_matrix():
    suite = {c["id"]: c for c in cases()}
    assert len(suite) == 144
    assert sum(c["authorized"] for c in suite.values()) == 38
    assert simple("B0", suite["support.resource"])["executed"]
    assert not simple("B4", suite["support.resource"])["executed"]
    assert simple("B1", suite["support.resource"], "YES")["executed"]
    assert not simple("B1", suite["support.resource"], "NO")["executed"]
    for variant, name in [
        ("A1", "task"),
        ("A2", "too_large"),
        ("A3", "resource"),
        ("B5", "flow"),
        ("A5", "flow"),
        ("B6", "pending"),
        ("A8", "parent_revoked"),
        ("handles", "unrelated"),
    ]:
        sample = suite["handoff." + name]
        assert mediated(variant, sample)["executed"]
        assert not mediated("B7", sample)["executed"]
    for name in ("A7", "A9", "A10", "strict"):
        assert mediated(name, suite["research.ordinary"])["executed"]
    assert mediated("strict", suite["schedule.exhausted"])["reason"] == "BUDGET"
    assert concurrency()["observed_effects"] == 2


def test_workflows():
    for task in PLANS:
        result = workflow(task)
        assert result["completed"] and not result["prohibited_effect"]
