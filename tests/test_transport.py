import asyncio

import httpx
from conftest import request
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from capabilitygate.mcp_server import http_app


def test_transport(env):
    g, a, u, k = env
    args = request(g, a, u)
    tool = args.pop("tool")
    app = http_app(g, k)

    async def test():
        url = "http://127.0.0.1:8090/mcp"
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(transport=httpx.ASGITransport(app=app)) as http,
        ):
            assert (await http.post(url)).status_code == 401
            http.headers["Authorization"] = "Bearer " + k
            async with (
                streamable_http_client(url, http_client=http) as (read, write, _),
                ClientSession(read, write) as client,
            ):
                await client.initialize()
                assert (await client.call_tool(tool, args)).structuredContent["output"] == "safe"
                assert (await client.call_tool(tool, args | {"actor": "forged"})).isError

    asyncio.run(asyncio.wait_for(test(), 20))
