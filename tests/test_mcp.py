import asyncio
import sys

from conftest import request
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def test_stdio(env):
    g, a, u, k = env
    r = request(g, a, u)
    name = r.pop("tool")

    async def run():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "capabilitygate.mcp_server"],
            env={"CG_DB": str(g.path), "CG_TOKEN": k},
        )
        async with stdio_client(params) as streams, ClientSession(*streams) as client:
            init = await client.initialize()
            assert init.protocolVersion == "2025-11-25"
            assert [x.name for x in (await client.list_tools()).tools] == [name]
            assert (await client.call_tool(name, r)).structuredContent["output"] == "safe"
            assert (await client.call_tool(name, r | {"resource": "other"})).structuredContent[
                "outcome"
            ] == "DENY"
            assert (await client.call_tool(name, {})).isError

    asyncio.run(asyncio.wait_for(run(), 60))
