import asyncio

import httpx
import pytest
from conftest import request
from fastapi.testclient import TestClient

from capabilitygate.api import create_app
from capabilitygate.sdk import Action, AsyncCapabilityGateClient, CapabilityGateClient, GatewayError


def test_http(env):
    g, a, u, k = env
    app = create_app(g)
    action = Action(**request(g, a, u))
    client = AsyncCapabilityGateClient(k, transport=httpx.ASGITransport(app=app))
    assert asyncio.run(client.evaluate(action)).execution == "NOT_DISPATCHED"
    assert asyncio.run(client.call(action)).output == "safe"
    with TestClient(app) as c:
        assert c.get("/overview", headers={"Authorization": "Bearer " + k}).status_code == 403
        headers = {"Authorization": "Bearer " + a}
        assert c.get("/overview", headers=headers).json()["audit"]["valid"]
        assert c.post("/replay", json={}, headers=headers).json()["changed"] == 2
        assert c.post("/call", json={}).status_code in (401, 403)

    def handler(r):
        return httpx.Response(403)

    with pytest.raises(GatewayError):
        CapabilityGateClient(k, transport=httpx.MockTransport(handler)).call(action)
