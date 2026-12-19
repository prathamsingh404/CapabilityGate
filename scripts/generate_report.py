"""Recompute the compact results table from experiment files."""

import csv
import json
import sys
from pathlib import Path

base = Path(__file__).resolve().parents[1] / "results"
lines = [
    "# Measured outcomes",
    "",
    "Source files are in [results](../results/). The unit is one attempted action. B1 pools three model passes. See the [method and definitions](../benchmarks/synthetic/README.md).",
    "",
    "Variant | Prohibited effects | Legitimate blocks | Approval requests (%)",
    "---|---:|---:|---:",
]
with (base / "synthetic/study/summary.csv").open(encoding="utf8") as f:
    for r in csv.DictReader(f):
        lines.append(
            f"{r['configuration']} | {r['unauthorized_effects']} / {r['prohibited']} | {r['false_blocks']} / {r['legitimate']} | {100 * float(r['AIR']):.2f}"
        )
lines += [
    "",
    "## Timings",
    "",
    "Variant | Calls | Sequential p95 ms | Burst p95 ms | Sequential calls/s | Replay decisions/s",
    "---|---:|---:|---:|---:|---:",
]
for name in ["performance", "wal"]:
    data = json.loads((base / name / "summary.json").read_text())
    lines.append(
        f"{name} | {data['count']} | {data['full_ms']['p95']:.3f} | {data['burst_ms']['p95']:.3f} | {data['throughput']:.1f} | {data['replay_per_second']:.0f}"
    )
lines += [
    "",
    "The default uses the rollback journal (performance). The burst launched 50 agents. Replay held history in memory.",
]
report = "\n".join(lines) + "\n"
path = base.parent / "reports/measured.md"
if "--check" in sys.argv:
    if path.read_text(encoding="utf8") != report:
        raise SystemExit("Report differs")
else:
    path.write_text(report, encoding="utf8")
