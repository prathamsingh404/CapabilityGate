"""Optional second opinion from a pinned local OPA executable."""

import json
import subprocess
from pathlib import Path

from .storage import encode


def check(binary, policy, facts):
    query = [
        str(Path(binary).resolve(strict=True)),
        "eval",
        "--fail",
        "--format=raw",
        "--stdin-input",
        "--data",
        str(Path(__file__).with_name("gate.rego")),
        "data.cg.outcomes",
    ]
    result = subprocess.run(
        query,
        input=encode({"policy": policy.model_dump(), "facts": facts}),
        capture_output=True,
        timeout=3,
        check=True,
        text=True,
    )
    return json.loads(result.stdout)
