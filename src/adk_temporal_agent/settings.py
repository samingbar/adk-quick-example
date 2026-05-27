from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

APP_NAME = "adk_temporal_support"
DEFAULT_MODEL = "demo-support"
DEFAULT_TASK_QUEUE = "adk-temporal-agent-task-queue"


def _optional_env(name: str) -> str | None:
    value = os.getenv(name)
    if value is None:
        return None
    value = value.strip()
    return value or None


def _optional_bool_env(name: str) -> bool | None:
    value = _optional_env(name)
    if value is None:
        return None
    normalized = value.lower()
    if normalized in {"1", "true", "t", "yes", "y", "on"}:
        return True
    if normalized in {"0", "false", "f", "no", "n", "off"}:
        return False
    raise ValueError(f"{name} must be true or false, got {value!r}")


@dataclass(frozen=True)
class TemporalSettings:
    address: str
    namespace: str
    task_queue: str
    api_key: str | None
    tls: bool | None

    @classmethod
    def from_env(cls) -> "TemporalSettings":
        return cls(
            address=_optional_env("TEMPORAL_ADDRESS") or "localhost:7233",
            namespace=_optional_env("TEMPORAL_NAMESPACE") or "default",
            task_queue=_optional_env("TEMPORAL_TASK_QUEUE") or DEFAULT_TASK_QUEUE,
            api_key=_optional_env("TEMPORAL_API_KEY"),
            tls=_optional_bool_env("TEMPORAL_TLS"),
        )


def model_name_from_env() -> str:
    return _optional_env("ADK_MODEL") or DEFAULT_MODEL
