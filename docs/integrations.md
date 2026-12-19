# Integration reference

The tested platform uses Python 3.12 and package version 0.1.0. See [uv.lock](../uv.lock). Use Gate only inside trusted code. A separate client needs no direct disk access.

| Route | Required role | Result |
| --- | --- | --- |
| POST /evaluate | agent or service | Check and record a decision without dispatch or new consent |
| POST /call | agent or service | Re-evaluate and possibly execute |
| GET /overview | administrator | Tenant records, journal check and local performance summary |
| POST /replay | administrator | Compare a JSON candidate with verified history under mode B |

Set a Bearer session in the Authorization header. Transport failure does not prove absence of side effects. Never automatically retry an ambiguous write. The FastAPI service checks host names and rejects POST bodies over 32 KiB or without a bounded Content-Length. Use only on trusted loopback.

```python
import os
from capabilitygate.sdk import Action, CapabilityGateClient, AsyncCapabilityGateClient
client = CapabilityGateClient(os.environ["CG_TOKEN"], timeout=15)
action = Action(task="report", tool="database.read", resource="record",
                grant=os.environ["CG_GRANT"], request_id="read01")
print(client.evaluate(action))
print(client.call(action))

async def inspect():
    return await AsyncCapabilityGateClient(os.environ["CG_TOKEN"]).evaluate(action)
```

Catch `GatewayError` for transport and response errors. Inspect execution even on ALLOW. Each SDK request opens a client with environment proxy inheritance disabled.

## MCP

Use a trusted launcher with `CG_DB` pointing to the protected database and `CG_TOKEN` set to a dedicated agent session. Run `uv run python -m capabilitygate.mcp_server` for stdio or append `--http` for stateless streamable HTTP at `http://127.0.0.1:8090/mcp`. HTTP requires that same session as a Bearer header. Start one process per identity. There is no OAuth authorization server. Avoid passing parent shell credentials.

[Official Python SDK](https://github.com/modelcontextprotocol/python-sdk) 1.30.0 negotiated [2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) in the subprocess test. Initialization, tool listing, schema checks, structured results, tool errors and denials are tested. HTTP uses the SDK client against in-process ASGI. Discovery reflects active grants and enabled built-ins at launch. Restart to refresh discovery. Calls recheck live permissions. Denials return a structured decision. Malformed arguments produce a tool error. The SDK correlates responses. A 15-second deadline cannot undo work that has already started. No remote upstream federation, prompts, resources or independent-client compatibility is claimed.

Read the [AgentLedger example](../examples/agentledger/), [AgentDojo experiment](../benchmarks/agentdojo/) and [dashboard guide](../dashboard/) for other integration boundaries.
