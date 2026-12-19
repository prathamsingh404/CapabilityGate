"""Real, disposable SQLite runs. No live credentials or reduced checks."""

import json
import math
import platform
import random
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from .gate import Gate
from .policy import decide, validate
from .replay import replay
from .storage import digest, uid


def stamp():
    return datetime.now(UTC).isoformat()


def stats(xs):
    data = sorted(xs)
    return {f"p{p}": data[math.ceil(p * len(data) / 100) - 1] for p in (50, 95, 99)}


def run(directory, n=1000, agents=50):
    import psutil

    if not 1 <= n <= 100000 or not 1 <= agents <= 100:
        raise ValueError("Bad dimensions")
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=True)
    cfg = {"n": n, "agents": agents, "warmup": 10}
    process = psutil.Process()
    hardware = {
        "cpu": platform.processor(),
        "ram": psutil.virtual_memory().total,
        "cores": psutil.cpu_count(),
    }
    revision = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
    manifest = {
        "experiment_id": uid(),
        "git_commit": revision,
        "configuration_digest": digest(cfg),
        "configuration": cfg,
        "dataset_version": "one-record-v1",
        "benchmark_version": "1",
        "hardware_configuration": hardware,
        "operating_system": platform.platform(),
        "python_version": sys.version,
        "dependency_versions": {p: version(p) for p in ("capabilitygate", "psutil", "pydantic")},
        "model_identifier": None,
        "model_configuration": None,
        "random_seed": 42,
        "start_time": stamp(),
        "run_status": "INCOMPLETE",
        "raw_result_location": "latency.json",
    }
    path = out / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2))
    with TemporaryDirectory() as folder:
        db = Path(folder) / "gate.db"
        g = Gate(db)
        a = g.init("bench")
        tool = "database.read"
        manifest["policy_version"] = g.activate(a, {"allow": [tool]})
        g.seed(a, "record", "synthetic")

        def setup(i):
            user, token = g.create(a, "agent", "agent" + str(i))
            grant = g.issue(
                a,
                user,
                {
                    "tool": tool,
                    "task": "job",
                    "resources": ["record"],
                    "max_calls": min(n + 20, 100000),
                    "max_bytes": 2000000,
                },
            )
            return token, {"grant": grant, "task": "job", "tool": tool, "resource": "record"}

        calls = [setup(i) for i in range(agents)]

        def measure(pair):
            start = time.perf_counter_ns()
            d = g.call(*pair)
            return [(time.perf_counter_ns() - start) / 1e6, d.duration_us / 1000, d.execution]

        for _ in range(10):
            measure(calls[0])
        size = db.stat().st_size
        process.cpu_percent()
        start = time.perf_counter()
        raw = [measure(calls[0]) for _ in range(n)]
        seconds = time.perf_counter() - start
        cpu = process.cpu_percent()
        rss = getattr(process.memory_info(), "peak_wset", process.memory_info().rss)
        growth = db.stat().st_size - size
        with ThreadPoolExecutor(agents) as pool:
            burst = list(pool.map(measure, calls))
        trace = g.records(a, "decision")[10 : n + 10]
        result = replay(trace, {})
        p = validate({"allow": [tool]})
        policy = []
        for d in trace:
            tick = time.perf_counter_ns()
            decide(p, d["snapshot"])
            policy.append((time.perf_counter_ns() - tick) / 1e6)
        latencies = [x[0] for x in raw]
        rng = random.Random(42)
        means = sorted(statistics.mean(rng.choices(latencies, k=n)) for _ in range(200))
        summary = {
            "count": n,
            "agents": agents,
            "full_ms": stats(latencies),
            "authorization_ms": stats([x[1] for x in raw]),
            "pdp_ms": stats(policy),
            "burst_ms": stats([x[0] for x in burst]),
            "descriptive_mean_interval_ms": [means[4], means[194]],
            "throughput": n / seconds,
            "cpu_percent": cpu,
            "rss_bytes": rss,
            "growth_bytes": growth,
            "replay_per_second": n / result["seconds"],
            "newly_blocked": result["newly_blocked"],
            "failures": sum(r[2] != "SUCCEEDED" for r in raw + burst),
        }
        (out / "latency.json").write_text(
            json.dumps({"sequential": raw, "concurrent": burst, "pdp_ms": policy})
        )
        (out / "summary.json").write_text(json.dumps(summary, indent=2))
        manifest.update(
            end_time=stamp(),
            run_status="SUCCESS"
            if not summary["failures"] and result["newly_blocked"] == n
            else "FAILED",
        )
        path.write_text(json.dumps(manifest, indent=2))
        return summary
