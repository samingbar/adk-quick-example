import inspect

from adk_temporal_agent.agent import lookup_order_tool, root_agent


def test_agent_is_named_for_temporal_support() -> None:
    assert root_agent.name == "temporal_support_agent"


def test_activity_tool_preserves_signature_for_adk_schema() -> None:
    parameters = inspect.signature(lookup_order_tool).parameters
    assert list(parameters) == ["order_id"]
    assert "order_id" in lookup_order_tool.__annotations__
