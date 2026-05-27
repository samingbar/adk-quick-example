from __future__ import annotations

import re
from collections.abc import AsyncGenerator
from typing import Any

from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.models.registry import LLMRegistry
from google.genai import types


class DemoSupportLlm(BaseLlm):
    """A deterministic ADK model for local Temporal smoke tests."""

    @classmethod
    def supported_models(cls) -> list[str]:
        return [r"demo-support"]

    async def generate_content_async(
        self,
        llm_request: LlmRequest,
        stream: bool = False,
    ) -> AsyncGenerator[LlmResponse, None]:
        tool_results = _latest_tool_results(llm_request)
        if return_result := tool_results.get("create_return_authorization"):
            yield _text_response(
                "Order {order_id} is eligible for return. I created return "
                "authorization {return_authorization} for reason: {reason}.".format(
                    order_id=return_result.get("order_id", "unknown"),
                    return_authorization=return_result.get(
                        "return_authorization", "unknown"
                    ),
                    reason=return_result.get("reason", "not specified"),
                )
            )
            return

        if escalation := tool_results.get("escalate_to_human"):
            yield _text_response(
                "This needs human review. I opened escalation {ticket_id}. "
                "{next_step}".format(
                    ticket_id=escalation.get("ticket_id", "unknown"),
                    next_step=escalation.get("next_step", ""),
                )
            )
            return

        if order := tool_results.get("lookup_order"):
            order_id = str(order.get("order_id", ""))
            if order.get("status") == "delivered":
                yield _function_call(
                    "create_return_authorization",
                    {
                        "order_id": order_id,
                        "reason": _return_reason(llm_request),
                    },
                )
                return
            yield _function_call(
                "escalate_to_human",
                {
                    "customer_id": str(order.get("customer_id", "UNKNOWN")),
                    "issue": (
                        f"Order {order_id} has status {order.get('status')} "
                        "and cannot be handled by self-service return."
                    ),
                },
            )
            return

        yield _function_call(
            "lookup_order",
            {"order_id": _order_id_from_request(llm_request)},
        )


def register_demo_model() -> None:
    LLMRegistry.register(DemoSupportLlm)


def _function_call(name: str, args: dict[str, Any]) -> LlmResponse:
    return LlmResponse(
        content=types.Content(
            role="model",
            parts=[types.Part.from_function_call(name=name, args=args)],
        )
    )


def _text_response(text: str) -> LlmResponse:
    return LlmResponse(
        content=types.Content(
            role="model",
            parts=[types.Part.from_text(text=text)],
        )
    )


def _latest_tool_results(llm_request: LlmRequest) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    for content in llm_request.contents:
        for part in content.parts or []:
            if part.function_response is None:
                continue
            response = part.function_response.response
            if isinstance(response, dict):
                results[part.function_response.name or ""] = response
    return results


def _order_id_from_request(llm_request: LlmRequest) -> str:
    text = _combined_text(llm_request)
    match = re.search(r"\b[Aa]\d{4}\b", text)
    return match.group(0).upper() if match else "A1001"


def _return_reason(llm_request: LlmRequest) -> str:
    text = _combined_text(llm_request).lower()
    if "damaged" in text:
        return "arrived damaged"
    if "late" in text:
        return "late delivery"
    return "customer requested return"


def _combined_text(llm_request: LlmRequest) -> str:
    chunks = []
    for content in llm_request.contents:
        for part in content.parts or []:
            if part.text:
                chunks.append(part.text)
    return "\n".join(chunks)
