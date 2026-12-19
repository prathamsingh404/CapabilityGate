"""Offline comparison. No execution dependency or mutable live state."""

import csv
import json
import time
from collections import Counter
from pathlib import Path

from .policy import decide, validate
from .storage import digest


def simulate_budget(f, usage):
    if f["failure"] not in (None, "BUDGET"):
        return
    if f["tool"] in ("database.read", "filesystem.read") and not f.get("version"):
        f["failure"] = "ABSENT"
        return
    f["failure"] = None
    for key, calls, used, maximum, limit in f["budgets"]:
        count, size = usage.setdefault(key, [calls, used])
        if count >= maximum or size + f["size"] > limit:
            f["failure"] = "BUDGET"


def replay(trace, candidate=None, mode="B"):
    start = time.perf_counter()
    if mode not in ("A", "B", "C"):
        raise ValueError("Use A, B or C")
    p = validate(candidate) if mode != "A" else None
    version = digest(p.model_dump()) if p else None
    matrix = Counter()
    rows = []
    usage = {}
    for d in trace:
        before = d["outcome"]
        after, reason = before, d["reason"]
        f = d.get("snapshot")
        matched = d["matched"]
        if p:
            if not f or before == "ERROR":
                after, reason = "UNREPLAYABLE", "INCOMPLETE"
            else:
                f = f.copy()
                try:
                    if d["policy_digest"] != version:
                        f["approved"] = False
                    if mode == "C":
                        simulate_budget(f, usage)
                        matched = [b[0] for b in f["budgets"]] if not f["failure"] else []
                    after, reason = decide(p, f)
                    if mode == "C" and after == "ALLOW" and not d["evaluate"]:
                        for key in matched:
                            usage[key][0] += 1
                            usage[key][1] += f["size"]
                except (KeyError, ValueError, TypeError, IndexError):
                    after, reason = "ERROR", "SNAPSHOT"
        matrix[before + " -> " + after] += 1
        rows.append(
            {
                "id": d["id"],
                "original": d["policy"],
                "before": before,
                "after": after,
                "old_reason": d["reason"],
                "reason": reason,
                "matched": matched,
                "grant_change": matched != d["matched"],
                "flow_change": (reason == "FLOW") != (d["reason"] == "FLOW"),
                "obligation_change": (before == "REQUIRE_APPROVAL")
                != (after == "REQUIRE_APPROVAL"),
            }
        )
    comparable = [r for r in rows if r["after"] not in ("UNREPLAYABLE", "ERROR")]
    return {
        "mode": mode,
        "candidate": version,
        "trace": digest(trace),
        "total": len(trace),
        "evaluated": len(comparable) if p else 0,
        "changed": sum(r["before"] != r["after"] for r in comparable),
        "newly_permitted": sum(
            r["before"] != "ALLOW" and r["after"] == "ALLOW" for r in comparable
        ),
        "newly_blocked": sum(r["before"] == "ALLOW" and r["after"] == "DENY" for r in comparable),
        "approval_changes": sum(r["obligation_change"] for r in comparable),
        "incomplete": sum(not d.get("snapshot") for d in trace),
        "unreplayable": sum(r["after"] == "UNREPLAYABLE" for r in rows),
        "errors": sum(r["after"] == "ERROR" for r in rows),
        "matrix": dict(matrix),
        "rows": rows,
        "seconds": time.perf_counter() - start,
        "limits": "Fixed action order and historical context. C varies budget only. No prediction of agent behavior or external outcomes.",
    }


def export(report, directory):
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    (path / "replay.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    rows = report["rows"]
    with (path / "replay.csv").open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]) if rows else ["id"])
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Policy comparison", ""] + [f"- {k} = {v}" for k, v in report.items() if k != "rows"]
    lines += ["", "Decision | Original policy | Before | After | Reason", "---|---|---|---|---"]
    lines += [
        f"{r['id']} | {r['original']} | {r['before']} | {r['after']} | {r['reason']}" for r in rows
    ]
    (path / "replay.md").write_text("\n".join(lines), encoding="utf8")
