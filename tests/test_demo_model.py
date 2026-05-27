import asyncio

from google.adk.models.llm_request import LlmRequest
from google.genai import types

from adk_temporal_agent.demo_model import DemoSupportLlm


async def _first_response(request: LlmRequest):
    model = DemoSupportLlm(model="demo-support")
    async for response in model.generate_content_async(request):
        return response
    raise AssertionError("demo model did not yield a response")


def test_demo_model_starts_by_looking_up_order() -> None:
    request = LlmRequest(
        contents=[
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text="Can customer C-100 return order A1001?"
                    )
                ],
            )
        ]
    )

    response = asyncio.run(_first_response(request))

    function_call = response.content.parts[0].function_call
    assert function_call.name == "lookup_order"
    assert function_call.args == {"order_id": "A1001"}


def test_demo_model_finalizes_after_return_authorization() -> None:
    request = LlmRequest(
        contents=[
            types.Content(
                role="user",
                parts=[types.Part.from_text(text="Return order A1001")],
            ),
            types.Content(
                role="user",
                parts=[
                    types.Part.from_function_response(
                        name="create_return_authorization",
                        response={
                            "order_id": "A1001",
                            "return_authorization": "RMA-A1001-123",
                            "reason": "arrived damaged",
                        },
                    )
                ],
            ),
        ]
    )

    response = asyncio.run(_first_response(request))

    assert "RMA-A1001-123" in response.content.parts[0].text
