# Industry evidence and checkpoints

Access date for this directory is 2026-12-19 UTC. Evidence comes from public pages only. No customer data, competitor accounts, personal contact information or live tool destinations were used. Links describe a moving snapshot. Recheck before depending on a product or citing its current availability.

## Checkpoint CG-I01

**Objective and requirements** — Screen open implementations and community concerns under §§3, 5 and 37.

**Files and implementation** — [oss.csv](oss.csv) records GitHub API metadata and SHA-256 of each retrieved default-branch README. [Discussion review](discussions.md) pairs questions with proposed checks. The source notes below identify the smaller subset inspected beyond the README.

**Research and commands** — The local survey used Python 3.12 urllib GET requests to `https://api.github.com/repos/{repository}` followed by the listed raw README URLs and `hashlib.sha256(response).hexdigest()`. For the source excerpts use `curl.exe -fsSL <raw-url>` and search for the named symbols. No installation or execution of these projects was attempted as part of this survey.

**Observed results** — 26 README files retrieved. GitHub reported NOASSERTION for two license records. 23 discussions screened across GitHub, Stack Overflow, Hacker News and Reddit. Validation command from the project root in PowerShell follows.

```powershell
$rows = Import-Csv research/industry/oss.csv
if ($rows.Count -ne 26 -or ($rows | Where-Object { $_.readme_sha256 -notmatch '^[a-f0-9]{64}$' })) { throw 'invalid sample' }
```

**Security review** — Source inspection shows what the selected files implement. It cannot establish deployed defaults or enforcement under all configurations. License hints from GitHub are scoped to repositories. They provide no assurance about a vendor's hosted service, bundled components, or licensing of a particular release.

**Status** — PARTIAL. The Lobsters result could not be opened and the single-seed thread came from r/learnmachinelearning. Coverage of r/MachineLearning remains unverified. Next link each comparison to its evidence.

## Source excerpts inspected

| Project | Observation | Consequence for this project |
|---|---|---|
| [ToolHive](https://raw.githubusercontent.com/stacklok/toolhive/main/pkg/authz/authorizers/cedar/core.go) | IsAuthorized and preprocessArguments expose Cedar evaluation and a prefix convention for tool arguments. | Check the encoding accepted at dispatch. |
| [OPA](https://raw.githubusercontent.com/open-policy-agent/opa/main/v1/plugins/logs/plugin.go) | The decision log plugin has a configurable MaskDecision with a default policy path. | Treat masking configuration and storage access as security controls. |
| [ContextForge](https://raw.githubusercontent.com/IBM/mcp-context-forge/main/mcpgateway/services/tool_service.py) | _validate_tool_input_arguments accepts an argument map and schema. | Test both structural validity and authority over a valid destination. |
| [OpenAI Agents Python](https://raw.githubusercontent.com/openai/openai-agents-python/main/src/agents/run_state.py) | approve accepts a ToolApprovalItem and an always_approve option. There is a separate reject method. | State whether consent applies once or persists. |
| [Invariant](https://raw.githubusercontent.com/invariantlabs-ai/invariant/main/invariant/analyzer/policy.py) | The module exposes analyze, analyze_pending and analyze_trace. | Historical policy analysis has direct prior art. |
| [MCP Python SDK](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/src/mcp/server/auth/middleware/bearer_auth.py) | A BearerAuthBackend implements the authentication backend interface. | Distinguish transport credentials from a capability to invoke a particular operation. |
