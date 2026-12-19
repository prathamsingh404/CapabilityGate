"""Use installed CLI, approved fixtures and real loopback HTTP clients."""

import asyncio
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import uvicorn

from capabilitygate import Gate
from capabilitygate.api import create_app
from capabilitygate.sdk import Action, AsyncCapabilityGateClient, CapabilityGateClient


def smoke(root):
    db = root / "smoke.db"

    def cli(*args, token="", expect=0):
        result = subprocess.run(
            [str(Path(sys.executable).parent / ("cg.exe" if os.name == "nt" else "cg")), *args],
            check=False,
            capture_output=True,
            text=True,
            env={**os.environ, "CG_DB": str(db), "CG_TOKEN": token},
            timeout=40,
        )
        if result.returncode != expect:
            raise RuntimeError(args[0], result.returncode)
        return json.loads(result.stdout)

    assert cli("demo")["audit"]
    admin = cli("init", "lab")["token"]
    worker = cli("principal", "create", "agent", "worker", token=admin)
    cli("seed", "record", "synthetic", token=admin)
    cli("register", "database.read", token=admin)
    cli("policy", "activate", "policies/demo.json", token=admin)
    scope = root / "scope.json"
    scope.write_text(json.dumps({"task": "job", "tool": "database.read", "resources": ["record"]}))
    grant = cli("grant", "issue", worker["id"], str(scope), token=admin)["grant"]
    action = Action(task="job", resource="record", grant=grant, tool="database.read")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(create_app(Gate(db)), log_level="error"))
        worker_thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        worker_thread.start()
        try:
            for _ in range(200):
                if server.started:
                    break
                time.sleep(0.05)
            url = "http://127.0.0.1:" + str(sock.getsockname()[1])
            client = CapabilityGateClient(worker["token"], url)
            assert client.evaluate(action).execution == "NOT_DISPATCHED"
            assert client.call(action).output == "synthetic"
            assert (
                asyncio.run(AsyncCapabilityGateClient(worker["token"], url).call(action)).output
                == "synthetic"
            )
        finally:
            server.should_exit = True
            worker_thread.join(5)
    cli("grant", "revoke", grant, token=admin)
    scope.write_text(action.model_dump_json())
    assert (
        cli("evaluate", str(scope), "--execute", token=worker["token"], expect=3)["reason"]
        == "REVOKED"
    )
    assert cli("audit", "verify", token=admin)["valid"]
    assert (
        cli("replay", "--candidate", "policies/tight.json", "--out", str(root), token=admin)[
            "newly_blocked"
        ]
        == 3
    )
    assert cli("benchmark", "--n", "12", "--agents", "4", "--out", str(root))["failures"] == 0
    assert cli("report", "--directory", str(root))["manifest"]["run_status"] == "SUCCESS"
    print("CLI, HTTP clients, revocation, audit, replay and disposable benchmark passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        smoke(Path(folder))
