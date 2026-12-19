"""Check finite models and prove the test harness notices selected defects."""

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
JAR_DIGEST = "b6cd3c359d6b9f5ee8af6699fb8e0e87606cbbff644954fbe79fd8f4b68da6f7"
CASES = [
    ("CapabilityLifecycle", "tenant = 1", "TRUE", "Isolated"),
    ("ApprovalLifecycle", 'action = "intended"', "TRUE", "Bound"),
]


def check(java, jar, name, old, new, invariant, mutant):
    tla = (BASE / f"{name}.tla").read_text()
    cfg = (BASE / f"{name}.cfg").read_text()
    if mutant:
        if tla.count(old) != 1:
            raise ValueError("Mutation site changed")
        tla = tla.replace(old, new)
    with tempfile.TemporaryDirectory() as work:
        (Path(work) / f"{name}.tla").write_text(tla)
        (Path(work) / f"{name}.cfg").write_text(cfg)
        result = subprocess.run(
            [
                java,
                "-XX:+UseParallelGC",
                "-Xmx512m",
                "-cp",
                str(jar),
                "tlc2.TLC",
                "-workers",
                "1",
                "-fp",
                "0",
                "-seed",
                "42",
                name,
            ],
            cwd=work,
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
        )
    lines = result.stdout + result.stderr
    expected = (
        f"Invariant {invariant} is violated"
        if mutant
        else "Model checking completed. No error has been found."
    )
    if expected not in lines or bool(result.returncode) != mutant:
        raise RuntimeError(lines)
    stats = re.search(r"(\d+) states generated, (\d+) distinct states found", lines)
    return {
        "model": name,
        "config": cfg.splitlines(),
        "source_sha256": hashlib.sha256(tla.encode()).hexdigest(),
        "replacement": [old, new] if mutant else None,
        "tlc": lines.splitlines()[0],
        "result": expected,
        "generated": int(stats[1]),
        "distinct": int(stats[2]),
        "counterexample": [s for s in lines.splitlines() if s.startswith(("State ", "/\\"))],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--java", default=os.environ.get("JAVA", "java"))
    parser.add_argument("--jar", type=Path, default=BASE / "tla2tools.jar")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    jar = args.jar.resolve()
    if hashlib.sha256(jar.read_bytes()).hexdigest() != JAR_DIGEST:
        raise ValueError("Use the pinned TLA+ 1.8.0 jar")
    start = datetime.now(UTC)
    results = [check(args.java, jar, *case, mutant) for mutant in (False, True) for case in CASES]
    report = {
        "start": start.isoformat(),
        "end": datetime.now(UTC).isoformat(),
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=BASE, text=True
        ).strip(),
        "platform": platform.platform(),
        "java": subprocess.run(
            [args.java, "-version"], capture_output=True, text=True, check=True
        ).stderr.splitlines()[0],
        "jar_sha256": JAR_DIGEST,
        "seed": 42,
        "results": results,
    }
    serialized = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(serialized, encoding="utf-8")
    else:
        print(serialized)


if __name__ == "__main__":
    main()
