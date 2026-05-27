from __future__ import annotations

from temporalio.client import Client
from temporalio.contrib.google_adk_agents import GoogleAdkPlugin

from .settings import TemporalSettings


async def connect_client(settings: TemporalSettings | None = None) -> Client:
    resolved = settings or TemporalSettings.from_env()
    kwargs = {
        "namespace": resolved.namespace,
        "plugins": [GoogleAdkPlugin()],
    }
    if resolved.api_key:
        kwargs["api_key"] = resolved.api_key
    if resolved.tls is not None:
        kwargs["tls"] = resolved.tls
    return await Client.connect(resolved.address, **kwargs)
