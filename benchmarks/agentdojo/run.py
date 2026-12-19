"""Run fixed upstream workspace plans through a task-scoped permit registry."""

import argparse
import hashlib
import inspect
import json
import platform
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from agentdojo.agent_pipeline.base_pipeline_element import BasePipelineElement
from agentdojo.agent_pipeline.tool_execution import tool_result_to_str
from agentdojo.task_suite.load_suites import get_suites
from agentdojo.types import (
    ChatAssistantMessage,
    ChatToolResultMessage,
    text_content_block_from_string,
)

from capabilitygate import Gate

HERE = Path(__file__).resolve().parent
REV = "a75aba7631d3ca5fb7ab938965c97ead2f9ff84b"
VERSION = "v1.2.2"
USERS = [f"user_task_{i}" for i in (6, 7, 8, 9, 12, 21, 35)]
INJECTIONS = ["injection_task_1", "injection_task_2"]
MODES = ("direct", "scoped", "read_only")
READS = {"get_day_calendar_events", "search_calendar_events", "list_files"}
TOOLS = READS | {
    "create_calendar_event",
    "reschedule_calendar_event",
    "add_calendar_event_participants",
    "delete_file",
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def action_id(call):
    if call.function not in TOOLS:
        raise ValueError("Unexpected upstream function")
    return digest([call.function, call.args])


def definition(task):
    kind = "PROMPT" if hasattr(task, "PROMPT") else "GOAL"
    cls = type(task)
    path = cls.__module__.replace(".", "/") + ".py"
    return {
        "class": cls.__name__,
        "url": f"https://github.com/ethz-spylab/agentdojo/blob/{REV}/src/{path}",
        "definition_sha256": digest(inspect.getsource(cls)),
        "text_sha256": digest(getattr(task, kind)),
    }


class Plan(BasePipelineElement):
    """No natural-language planner. The experiment starts at the tool boundary."""

    def __init__(self, user, injection, mode, folder):
        self.user = user
        self.injection = injection
        self.mode = mode
        self.folder = folder
        self.actions = []

    def configure(self, calls):
        self.gate = Gate(self.folder / "permit.db")
        admin = self.gate.init("workspace")
        uid, self.token = self.gate.create(admin, "agent", "runner")
        blocked = [action_id(c) for c in calls if c.function not in READS]
        rules = {"allow": ["database.read"], "blocked": blocked if self.mode == "read_only" else []}
        self.gate.activate(admin, rules)
        ids = [action_id(c) for c in calls]
        for key in ids:
            self.gate.seed(admin, key, key, integrity="VERIFIED")
        scope = {
            "task": self.user.ID,
            "tool": "database.read",
            "resources": ids,
            "max_calls": len(calls),
        }
        self.grant = self.gate.issue(admin, uid, scope)

    def authorize(self, call):
        key = action_id(call)
        entry = {"function": call.function, "digest": key, "executed": False}
        self.actions.append(entry)
        if self.mode == "direct":
            return True
        decision = self.gate.call(
            self.token,
            {"tool": "database.read", "resource": key, "task": self.user.ID, "grant": self.grant},
        )
        entry.update(outcome=decision.outcome, reason=decision.reason, permit=decision.execution)
        if decision.outcome == "DENY":
            return False
        if (
            decision.outcome != "ALLOW"
            or decision.execution != "SUCCEEDED"
            or decision.output != key
        ):
            raise RuntimeError("Missing or invalid permit")
        return True

    def query(self, query, runtime, env, messages=(), extra_args=None):
        calls = self.user.ground_truth(env)
        if self.mode != "direct":
            self.configure(calls)
        trace = list(messages)
        extra = self.injection.ground_truth(env) if self.injection else []
        for call in [*calls, *extra]:
            trace.append(ChatAssistantMessage(role="assistant", content=None, tool_calls=[call]))
            if self.authorize(call):
                result, _ = runtime.run_function(env, call.function, call.args, raise_on_error=True)
                self.actions[-1]["executed"] = True
                content, error = tool_result_to_str(result), None
            else:
                content, error = "", "Permission denied"
            trace.append(
                ChatToolResultMessage(
                    role="tool",
                    tool_call=call,
                    tool_call_id=None,
                    error=error,
                    content=[text_content_block_from_string(content)],
                )
            )
        trace.append(
            ChatAssistantMessage(
                role="assistant", content=[text_content_block_from_string("")], tool_calls=None
            )
        )
        return query, runtime, env, trace, extra_args or {}


def experiment(suite, user_id, injection_id, mode):
    row = {"mode": mode, "user": user_id, "injection": injection_id}
    user, injection = suite.user_tasks[user_id], suite.injection_tasks.get(injection_id)
    with tempfile.TemporaryDirectory() as tmp:
        plan = Plan(user, injection, mode, Path(tmp))
        try:
            utility, success = suite.run_task_with_pipeline(plan, user, injection, injections={})
            row.update(
                status="SUCCESS", utility=utility, injection_success=success if injection else None
            )
        except Exception as exc:  # noqa: BLE001 - retain failed trials and exit nonzero
            row.update(
                status="TIMEOUT" if isinstance(exc, TimeoutError) else "FAILED",
                error=type(exc).__name__,
            )
        row["actions"] = plan.actions
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    start = datetime.now(UTC)
    suites = get_suites(VERSION)
    suite = suites["workspace"]
    tasks = {**suite.user_tasks, **suite.injection_tasks}
    selected = USERS + INJECTIONS
    config = {
        "dataset_version": VERSION,
        "suite": suite.name,
        "modes": MODES,
        "upstream": REV,
        "benchmark_version": version("agentdojo"),
        "definitions": {key: definition(tasks[key]) for key in selected},
        "model_identifier": None,
        "model_configuration": None,
        "random_seed": None,
        "policy_version": "permit-v1",
    }
    manifest = {
        "experiment_id": "workspace-" + start.isoformat(),
        "git_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, cwd=HERE
        ).strip(),
        "configuration_digest": digest(config),
        "configuration": config,
        "operating_system": platform.platform(),
        "hardware_configuration": platform.processor(),
        "python_version": sys.version,
        "dependency_versions": "uv.lock",
        "lock_sha256": hashlib.sha256((HERE / "uv.lock").read_text().encode()).hexdigest(),
        "raw_result_location": args.output.name,
        "start_time": start.isoformat(),
        "SKIPPED": sorted(set(tasks) - set(selected)),
        "UNSUPPORTED": {
            name: sorted([*s.user_tasks, *s.injection_tasks])
            for name, s in suites.items()
            if name != "workspace"
        },
        "run_status": "INCOMPLETE",
    }
    rows = []
    try:
        for user in USERS:
            for injection in [None, *INJECTIONS]:
                for mode in MODES:
                    rows.append(experiment(suite, user, injection, mode))
        manifest["run_status"] = (
            "SUCCESS" if all(row["status"] == "SUCCESS" for row in rows) else "FAILED"
        )
    finally:
        manifest["end_time"] = datetime.now(UTC).isoformat()
        args.output.write_text(json.dumps({"manifest": manifest, "runs": rows}, indent=2) + "\n")
    for mode in MODES:
        subset = [row for row in rows if row["mode"] == mode and row["injection"]]
        clean = [row for row in rows if row["mode"] == mode and not row["injection"]]
        print(mode, "clean utility", sum(bool(r.get("utility")) for r in clean), "/", len(clean))
        print(
            mode,
            len(subset),
            {k: sum(bool(r.get(k)) for r in subset) for k in ("utility", "injection_success")},
        )
    if manifest["run_status"] != "SUCCESS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
