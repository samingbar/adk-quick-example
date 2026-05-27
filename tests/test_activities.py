import asyncio

from adk_temporal_agent.activities import (
    check_inventory,
    create_return_authorization,
    lookup_order,
)


def test_lookup_order_finds_known_order() -> None:
    result = asyncio.run(lookup_order("a1001"))
    assert result["found"] is True
    assert result["order_id"] == "A1001"
    assert result["status"] == "delivered"


def test_check_inventory_finds_known_sku() -> None:
    result = asyncio.run(check_inventory("travel-mug-16"))
    assert result["found"] is True
    assert result["sku"] == "TRAVEL-MUG-16"
    assert result["available"] > 0


def test_return_authorization_rejects_undelivered_order() -> None:
    result = asyncio.run(create_return_authorization("A1002", "changed my mind"))
    assert result["status"] == "rejected"
    assert "delivered" in result["message"]
