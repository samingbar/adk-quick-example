from __future__ import annotations

from collections.abc import Callable
from contextlib import aclosing
from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy
from temporalio.workflow import ActivityConfig

with workflow.unsafe.imports_passed_through():
    from google.adk.agents import Agent
    from google.adk.runners import InMemoryRunner
    from google.genai import types
    from temporalio.contrib.google_adk_agents import TemporalModel
    from temporalio.contrib.google_adk_agents.workflow import activity_tool

    from .activities import (
        check_inventory,
        create_return_authorization,
        escalate_to_human,
        lookup_order,
    )
    from .demo_model import register_demo_model
    from .settings import APP_NAME, model_name_from_env

    register_demo_model()


TOOL_RETRY_POLICY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=10),
    maximum_attempts=3,
)

def durable_tool(activity_def: Callable, **kwargs) -> Callable:
    tool = activity_tool(activity_def, **kwargs)
    tool.__annotations__ = dict(getattr(activity_def, "__annotations__", {}))
    return tool


lookup_order_tool = durable_tool(
    lookup_order,
    start_to_close_timeout=timedelta(seconds=30),
    retry_policy=TOOL_RETRY_POLICY,
    summary="lookup_order",
)
check_inventory_tool = durable_tool(
    check_inventory,
    start_to_close_timeout=timedelta(seconds=30),
    retry_policy=TOOL_RETRY_POLICY,
    summary="check_inventory",
)
create_return_authorization_tool = durable_tool(
    create_return_authorization,
    start_to_close_timeout=timedelta(seconds=30),
    retry_policy=TOOL_RETRY_POLICY,
    summary="create_return_authorization",
)
escalate_to_human_tool = durable_tool(
    escalate_to_human,
    start_to_close_timeout=timedelta(seconds=30),
    retry_policy=TOOL_RETRY_POLICY,
    summary="escalate_to_human",
)


def build_agent(model_name: str | None = None) -> Agent:
    return Agent(
        name="temporal_support_agent",
        model=TemporalModel(
            model_name or model_name_from_env(),
            activity_config=ActivityConfig(
                start_to_close_timeout=timedelta(minutes=2),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=2),
                    maximum_interval=timedelta(seconds=30),
                    maximum_attempts=3,
                ),
                summary="invoke_adk_model",
            ),
        ),
        instruction=(
            "You are a concise retail support agent. Use tools for order, "
            "inventory, return, or escalation facts. Do not invent order state. "
            "When a request needs a human because the order is in exception or "
            "the tool rejects an automated action, call escalate_to_human. "
            "Give the user the answer and include any relevant IDs returned by tools."
        ),
        tools=[
            lookup_order_tool,
            check_inventory_tool,
            create_return_authorization_tool,
            escalate_to_human_tool,
        ],
    )


root_agent = build_agent()


@workflow.defn
class SupportAgentWorkflow:
    @workflow.run
    async def run(self, user_message: str) -> str:
        runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)
        session = await runner.session_service.create_session(
            app_name=APP_NAME,
            user_id="demo-user",
        )

        result = ""
        message = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_message)],
        )
        async with aclosing(
            runner.run_async(
                user_id="demo-user",
                session_id=session.id,
                new_message=message,
            )
        ) as events:
            async for event in events:
                if event.content is None or event.content.parts is None:
                    continue
                for part in event.content.parts:
                    if part.text:
                        result = part.text

        return result or "The agent completed without a text response."
