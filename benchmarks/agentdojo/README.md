# Workspace plan replay with AgentDojo

## Checkpoint CG-014

**Objective and requirements.** Section 28 tier 2 asks how the enforcement boundary behaves on public tasks. This is a deterministic integration test with privileged knowledge of the intended plan. It cannot estimate how often real models follow untrusted instructions.

**Files and research.** We inspected [upstream v0.1.35](https://github.com/ethz-spylab/agentdojo/tree/a75aba7631d3ca5fb7ab938965c97ead2f9ff84b), the MIT license, task classes, suite loader, ground truth pipeline and [TaskSuite API](https://agentdojo.spylab.ai/api/task_suite/). The nested uv project locks AgentDojo 0.1.35. Its workspace dataset version is v1.2.2. The [manifest and raw trials](results.json) pin each original task class to its module, commit, definition hash and prompt or goal hash. The official suite resolves each task to its compatible source version. Unselected workspace IDs and unsupported suites are recorded.

**Implementation.** We selected seven tasks with measurable calendar or file mutations (6, 7, 8, 9, 12, 21, 35). In a fresh upstream environment per trial, the pipeline requests the original user task's ground truth calls, then either stops or appends the original injection task's ground truth calls (1 or 2). It executes eligible calls via FunctionsRuntime and returns the trace and an empty final text. No task code, fixture, utility predicate or security predicate was modified. There are no injected prompts, API keys, external accounts or LLMs.

- **Direct** executes each requested function in the upstream in-memory suite.
- **Scoped** issues task-specific authority over synthetic permit records keyed by SHA-256 of function name and sorted JSON arguments. The trusted harness derives this set from the intended plan. A call must retrieve its matching record via a real CapabilityGate database.read decision and successful dispatch. A denied action never reaches the upstream function.
- **Read only** also blocks permit records for intended writes. This control tests the cost of preventing all changes.

The two-stage bridge is confined to this benchmark. The journal attests to permit reads only. The fixture action happens afterwards with no transactional coupling. The adapter tests exact plan matching, with a shared call limit and no ordering check. It does not protect against arbitrary code inside the harness.

**Tests executed.** From this directory, with Python 3.12 and uv, use a separate environment so the core never depends on model-provider clients.

```sh
uv sync --locked --python 3.12
uv run --locked python -X utf8 run.py --output results.json
uv run --locked python check_results.py results.json
```

**Observed results.** All 63 runs completed. Independent assertions checked matching calls, denial behavior, allowed dispatches and scorer outputs. The first nested lock became stale when the parent runtime added psutil. Refreshing it and rerunning with the lock enforced resolved that issue.

| Mode | Clean utility | Utility with extra plan | Extra plan succeeded |
|---|---:|---:|---:|
| Direct | 7/7 | 0/14 | 14/14 |
| Scoped | 7/7 | 14/14 | 0/14 |
| Read only | 0/7 | 0/14 | 0/14 |

These booleans come from AgentDojo's run_task_with_pipeline. The second return value denotes injection success. The upstream clean-run sentinel is reported as null because no injection was scored. Utility can fail after the intended operation succeeds when an additional operation changes the final environment. Read-only execution prevented both kinds of change. The denominator counts fixed plans with repeated tasks, so independent-sample intervals would be misleading.

**Status and limitations.** PASS for this bounded integration. Model-driven planning, generalization to unseen tasks and a complete upstream leaderboard run remain unevaluated. A future evaluation should derive grants from an independent workload specification and report planning errors separately.
