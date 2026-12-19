"""Trusted launcher supplies a dedicated agent session, never an admin token."""

import asyncio
import os

from mcp.server.fastmcp import FastMCP

from .gate import Gate
from .grants import chain
from .policy import Decision


def build(g, token):
    server = FastMCP("CapabilityGate")
    with g.tx(token, ("agent", "service")) as t:
        names = {
            r["tool"]
            for r in t.items("grant")
            if r["subject"] == t.actor
            and not chain(t, r["id"])[1]
            and t.get("registry", r["tool"], {"enabled": True})["enabled"]
        }

    def expose(tool):
        @server.tool(name=tool, description="Mediated local fixture operation")
        async def invoke(
            task: str,
            grant: str,
            resource: str,
            text: str = "",
            approval: str | None = None,
            request_id: str | None = None,
        ) -> Decision:
            data = {
                "tool": tool,
                "task": task,
                "grant": grant,
                "resource": resource,
                "text": text,
                "approval": approval,
                "request_id": request_id,
            }
            async with asyncio.timeout(15):
                result = await asyncio.to_thread(g.call, token, data)
                return result

    for name in sorted(names):
        expose(name)
    return server


if __name__ == "__main__":
    build(Gate(os.environ["CG_DB"]), os.environ.pop("CG_TOKEN")).run(transport="stdio")
