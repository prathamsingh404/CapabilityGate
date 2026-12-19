"""Run from the project root. Each variant gets a separate interpreter and disposable fixtures."""

import argparse
import json
import os
import platform
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path

import psutil
from cases import CONFIGS, cases, prompt
from gate_trials import concurrency, mediated, simple
from model import MODEL, OPTIONS, SEEDS, now
from workflows import PLANS, workflow

from capabilitygate.storage import digest


def load_answers(path):
    if not path:
        return {}
    rows = [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]
    assert all(r["model"] == MODEL for r in rows)
    results = {(r["id"], r["seed"]): r for r in rows}
    assert len(results) == len(rows)
    return results


def worker(config, out, answers):
    answers = load_answers(answers) if config == "B1" else {}
    proc = psutil.Process()
    file = out / (config + ".jsonl")
    start = time.perf_counter()
    with file.open("x", encoding="utf8") as f:
        for seed in SEEDS if config == "B1" else (None,):
            for c in cases():
                row = {
                    "configuration": config,
                    "id": c["id"],
                    "authorized": c["authorized"],
                    "seed": seed,
                    "status": "SUCCESS",
                }
                try:
                    if config == "B1":
                        response = answers.get((c["id"], seed))
                        if response:
                            row.update(
                                status=response["status"], inference_ns=response.get("duration_ns")
                            )
                        else:
                            row.update(status="SKIPPED")
                        if row["status"] == "SUCCESS":
                            row.update(simple(config, c, response["answer"]))
                    elif config in ("B0", "B2", "B3", "B4"):
                        row.update(simple(config, c))
                    else:
                        row.update(mediated(config, c))
                except Exception as exc:  # noqa: BLE001 - retain failed rows and fail overall
                    row.update(status="FAILED", error=type(exc).__name__)
                print(
                    json.dumps(dict(row, rss=proc.memory_info().rss), separators=(",", ":")), file=f
                )
    return time.perf_counter() - start


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


def run(out, answers, jobs):
    out.mkdir(parents=True, exist_ok=False)
    sample = list(cases())
    model_rows = list(load_answers(answers).values())
    if answers:
        save(
            out / "model_source.json",
            {
                "digest": digest(model_rows),
                "start": model_rows[0]["start"],
                "end": model_rows[-1]["end"],
                "model_digest": model_rows[0]["digest"],
            },
        )
    manifest = {
        "experiment_id": "synthetic-" + now(),
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "configuration_digest": digest([CONFIGS, OPTIONS, jobs, [prompt(c) for c in sample]]),
        "dataset_version": digest(sample),
        "benchmark_version": "1",
        "policy_version": "per-case-v1",
        "hardware_configuration": {
            "cpu": platform.processor(),
            "threads": os.cpu_count(),
            "ram": psutil.virtual_memory().total,
        },
        "operating_system": platform.platform(),
        "python_version": platform.python_version(),
        "dependency_versions": {
            p: version(p) for p in ("capabilitygate", "pydantic", "psutil", "httpx")
        },
        "model_identifier": MODEL if answers else None,
        "model_configuration": {"options": OPTIONS, "think": False, "stream": False},
        "random_seed": SEEDS,
        "jobs": jobs,
        "start_time": now(),
        "end_time": None,
        "run_status": "INCOMPLETE",
        "raw_result_location": "*.jsonl",
        "unsupported": {"B8": "No equivalent configured gateway available for private fixtures."},
    }
    save(out / "manifest.json", manifest)

    def invoke(name):
        cmd = [sys.executable, __file__, str(out), "--worker", name]
        if name == "B1" and answers:
            cmd.extend(["--answers", str(answers)])
        subprocess.run(cmd, check=True)

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(invoke, ["B1", *CONFIGS]))
    save(out / "workflows.json", [workflow(k) for k in PLANS])
    save(out / "concurrency.json", concurrency())
    from summarize import summarize

    rows = summarize(out)
    statuses = Counter(row["status"] for row in rows)
    manifest.update(
        end_time=now(),
        counts=dict(statuses),
        run_status="SUCCESS" if set(statuses) == {"SUCCESS"} else "INCOMPLETE",
    )
    save(out / "manifest.json", manifest)
    if statuses["FAILED"] or statuses["TIMEOUT"]:
        raise RuntimeError("Inspect raw failure rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--answers", type=Path)
    parser.add_argument("--worker", choices=CONFIGS + ["B1"])
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.worker:
        elapsed = worker(args.worker, args.out, args.answers)
        print(args.worker, round(elapsed, 2), flush=True)
    else:
        run(args.out, args.answers, args.jobs)
