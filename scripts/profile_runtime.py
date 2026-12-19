"""Per-function instrumented cost, including actual approvals and commits."""

import cProfile
import json
import platform
import pstats
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

from capabilitygate import Gate
from capabilitygate.benchmark import stamp
from capabilitygate.storage import digest, uid


def run(out):
    start = stamp()
    with tempfile.TemporaryDirectory() as folder:
        g = Gate(Path(folder) / "p.db")
        admin = g.init("bench")
        actor, token = g.create(admin, "agent", "worker")
        _, review = g.create(admin, "approver", "human")
        tool = "database.read"
        policy = g.activate(admin, {"allow": [tool]})
        g.seed(admin, "record", "test")
        grant = g.issue(
            admin,
            actor,
            {
                "task": "job",
                "tool": tool,
                "resources": ["record"],
                "max_calls": 200,
                "approval": True,
            },
        )
        r = {"task": "job", "tool": tool, "grant": grant, "resource": "record"}

        def step():
            decision = g.call(token, r)
            g.resolve(review, decision.approval)
            if g.call(token, r | {"approval": decision.approval}).execution != "SUCCEEDED":
                raise RuntimeError("Trial failed")

        for _ in range(5):
            step()
        profiler = cProfile.Profile()
        profiler.enable()
        for _ in range(100):
            step()
        profiler.disable()
        entries = []
        for (filename, line, name), (cc, calls, own, total, _) in pstats.Stats(
            profiler
        ).stats.items():
            if (
                "capabilitygate" in filename.lower()
                and filename.endswith(".py")
                or "sqlite3" in name
            ):
                entries.append(
                    {
                        "function": Path(filename).name + " " + name,
                        "line": line,
                        "calls": calls,
                        "own_ms": own * 1000,
                        "cumulative_ms": total * 1000,
                    }
                )
        entries.sort(key=lambda e: -e["cumulative_ms"])
        cfg = {"iterations": 100, "warmup": 5, "approval": True}
        manifest = {
            "experiment_id": uid(),
            "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "configuration": cfg,
            "configuration_digest": digest(cfg),
            "dataset_version": "single-read",
            "benchmark_version": "1",
            "hardware_configuration": platform.processor(),
            "operating_system": platform.platform(),
            "python_version": sys.version,
            "dependency_versions": {
                p: version(p) for p in ("capabilitygate", "pydantic", "cryptography")
            },
            "model_identifier": None,
            "model_configuration": None,
            "random_seed": None,
            "policy_version": policy,
            "start_time": start,
            "end_time": stamp(),
            "run_status": "SUCCESS",
            "raw_result_location": "functions.json",
        }
        out.mkdir(parents=True, exist_ok=True)
        for key, obj in [("functions", entries), ("manifest", manifest)]:
            (out / (key + ".json")).write_text(json.dumps(obj, indent=2), encoding="utf8")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
