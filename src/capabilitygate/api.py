"""Loopback only. No CORS, no credential in URL and no management writes."""

import json
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .policy import Decision
from .replay import replay

Auth = Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]


def create_app(g, dashboard=None, summary=None):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
    )

    @app.middleware("http")
    async def size(request: Request, call_next):
        if request.method == "POST":
            length = request.headers.get("content-length", "")
            if (
                not length.isdigit()
                or len(length) > 6
                or int(length) > 32768
                or "transfer-encoding" in request.headers
            ):
                return JSONResponse({"error": "Length required or too large"}, 413)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Frame-Options"] = "DENY"
        return response

    @app.exception_handler(PermissionError)
    async def forbidden(request, exc):
        return JSONResponse({"error": "Access denied"}, 403)

    @app.post("/call")
    def call(request: dict, auth: Auth) -> Decision:
        return g.call(auth.credentials, request)

    @app.post("/evaluate")
    def evaluate(request: dict, auth: Auth) -> Decision:
        return g.call(auth.credentials, request, evaluate=True)

    @app.get("/overview")
    def overview(auth: Auth):
        k = auth.credentials
        report = {
            kind: g.records(k, kind)
            for kind in (
                "principal",
                "grant",
                "policy",
                "decision",
                "approval",
                "lineage",
                "outcome",
                "registry",
            )
        }
        report["audit"] = g.audit(k)
        report["benchmark"] = (
            json.loads(Path(summary).read_text()) if summary and Path(summary).is_file() else None
        )
        return report

    @app.post("/replay")
    def compare(candidate: dict, auth: Auth):
        k = auth.credentials
        if not g.audit(k)["valid"]:
            raise HTTPException(409, "Journal verification failed")
        try:
            return replay(g.records(k, "decision"), candidate)
        except ValueError:
            raise HTTPException(422, "Invalid policy") from None

    if dashboard and Path(dashboard).is_dir():
        app.mount("/", StaticFiles(directory=dashboard, html=True))
    return app
