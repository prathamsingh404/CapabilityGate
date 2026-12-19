"""Trusted launcher supplies a dedicated agent session, never an admin token."""

import asyncio
import os

from mcp.server.fastmcp import FastMCP

from .gate import Gate
from .grants import chain
from .policy import Decision


class StrictServer(FastMCP):
    async def call_tool(self, name, arguments):
        from .policy import Action

        try:
            Action(tool=name, **arguments)
        except (TypeError, ValueError):
            raise ValueError("Invalid tool arguments") from None
        return await super().call_tool(name, arguments)


def http_app(g, token):
    import secrets

    from starlette.responses import Response

    app = build(g, token).streamable_http_app()

    from starlette.middleware.base import BaseHTTPMiddleware

    async def verify(request, call_next):
        header = request.headers.get("authorization", "")
        if not secrets.compare_digest(header.encode(), ("Bearer " + token).encode()):
            return Response(status_code=401)
        try:
            with g.tx(token, ("agent", "service")):
                pass
        except PermissionError:
            return Response(status_code=403)
        return await call_next(request)

    app.add_middleware(BaseHTTPMiddleware, dispatch=verify)
    return app


def build(g, token):
    server = StrictServer("CapabilityGate", stateless_http=True, json_response=True)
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
    import sys

    gate = Gate(os.environ["CG_DB"])
    key = os.environ.pop("CG_TOKEN")
    if sys.argv[1:] == ["--http"]:
        import uvicorn

        uvicorn.run(http_app(gate, key), host="127.0.0.1", port=8090, access_log=False)
    else:
        build(gate, key).run(transport="stdio")
