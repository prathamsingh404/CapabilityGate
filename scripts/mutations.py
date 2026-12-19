"""Run selected regression tests on temporary copies. Never edit the checkout."""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

checks = [
    ("gate.py", 'a.resource not in g["resources"]', "False", "tests/test_slice.py::test_tools"),
    ("approvals.py", 'row["action"] != action', "False", "tests/test_approval.py::test_approval"),
    (
        "policy.py",
        'tool not in READS and f["label"]',
        'False and f["label"]',
        "tests/test_flow.py::test_join",
    ),
    ("grants.py", 'if g["revoked"]:', "if False:", "tests/test_grants.py::test_delegate"),
]
for module, original, replacement, test in checks:
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "capabilitygate"
        shutil.copytree("src/capabilitygate", target, ignore=shutil.ignore_patterns("__pycache__"))
        path = target / module
        data = path.read_text(encoding="utf8")
        if data.count(original) != 1:
            raise RuntimeError("Revisit mutation target")
        path.write_text(data.replace(original, replacement), encoding="utf8")
        run = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--tb=no", test],
            env={**os.environ, "PYTHONPATH": folder},
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        if run.returncode != 1 or "failed" not in run.stdout or " error" in run.stdout:
            raise RuntimeError("Inconclusive mutation check", module, run.returncode)
        print(module, test, "detected")
