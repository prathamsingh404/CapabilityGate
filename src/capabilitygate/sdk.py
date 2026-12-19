"""Typed sync and async clients. No implicit retry on transport errors."""

import httpx

from .policy import Action, Decision


class GatewayError(Exception):
    """Transport or protocol failure. Reconcile dispatch before retrying."""


class _Options:
    def __init__(
        self,
        token: str,
        base_url: str = "http://127.0.0.1:8080",
        timeout: float = 15,
        transport=None,
    ):
        self.options = {
            "base_url": base_url,
            "headers": {"Authorization": "Bearer " + token},
            "timeout": timeout,
            "trust_env": False,
            "transport": transport,
        }


class CapabilityGateClient(_Options):
    def call(self, action: Action, *, evaluate=False) -> Decision:
        try:
            with httpx.Client(**self.options) as client:
                response = client.post(
                    "/evaluate" if evaluate else "/call", json=action.model_dump()
                )
                return Decision.model_validate(response.raise_for_status().json())
        except (httpx.HTTPError, ValueError) as error:
            raise GatewayError("Request failed") from error

    def evaluate(self, action: Action) -> Decision:
        return self.call(action, evaluate=True)


class AsyncCapabilityGateClient(_Options):
    async def call(self, action: Action, *, evaluate=False) -> Decision:
        try:
            async with httpx.AsyncClient(**self.options) as client:
                response = await client.post(
                    "/evaluate" if evaluate else "/call", json=action.model_dump()
                )
                return Decision.model_validate(response.raise_for_status().json())
        except (httpx.HTTPError, ValueError) as error:
            raise GatewayError("Request failed") from error

    async def evaluate(self, action: Action) -> Decision:
        return await self.call(action, evaluate=True)
