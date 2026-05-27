from __future__ import annotations

import argparse
import asyncio
import uuid

from .agent import SupportAgentWorkflow
from .settings import TemporalSettings
from .temporal_client import connect_client


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Start the ADK support agent Temporal Workflow.",
    )
    parser.add_argument(
        "prompt",
        nargs="*",
        help="User prompt to send to the agent.",
    )
    parser.add_argument(
        "--workflow-id",
        help="Optional Workflow ID. Defaults to a random ID with an adk-agentic-loop prefix.",
    )
    return parser.parse_args()


async def main() -> None:
    args = _parse_args()
    settings = TemporalSettings.from_env()
    client = await connect_client(settings)
    prompt = " ".join(args.prompt).strip() or (
        "Can customer C-100 return order A1001 because it arrived damaged?"
    )
    workflow_id = args.workflow_id or f"adk-agentic-loop-{uuid.uuid4()}"

    result = await client.execute_workflow(
        SupportAgentWorkflow.run,
        prompt,
        id=workflow_id,
        task_queue=settings.task_queue,
    )
    print(result)


def run() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    run()
