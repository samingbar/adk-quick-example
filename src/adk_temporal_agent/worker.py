from __future__ import annotations

import asyncio

from temporalio.worker import Worker

from .activities import WORKER_ACTIVITIES
from .agent import SupportAgentWorkflow
from .settings import TemporalSettings
from .temporal_client import connect_client


async def main() -> None:
    settings = TemporalSettings.from_env()
    client = await connect_client(settings)
    worker = Worker(
        client,
        task_queue=settings.task_queue,
        workflows=[SupportAgentWorkflow],
        activities=WORKER_ACTIVITIES,
    )
    print(
        "Worker started "
        f"namespace={settings.namespace!r} "
        f"address={settings.address!r} "
        f"task_queue={settings.task_queue!r}"
    )
    await worker.run()


def run() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    run()
