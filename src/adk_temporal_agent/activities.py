from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from temporalio import activity

ORDERS: dict[str, dict[str, Any]] = {
    "A1001": {
        "customer_id": "C-100",
        "status": "delivered",
        "sku": "TRAVEL-MUG-16",
        "delivered_at": "2026-05-19",
        "return_window_days": 30,
        "notes": "Delivered by ground shipping. Eligible for self-service return.",
    },
    "A1002": {
        "customer_id": "C-101",
        "status": "in_transit",
        "sku": "NOISE-CANCEL-BUDS",
        "estimated_delivery": "2026-05-30",
        "notes": "Carrier scan delayed by 18 hours. No customer action needed yet.",
    },
    "A1003": {
        "customer_id": "C-100",
        "status": "exception",
        "sku": "ERGONOMIC-CHAIR",
        "estimated_delivery": "2026-05-23",
        "notes": "Shipment exception. Requires human review before refund or replacement.",
    },
}

INVENTORY: dict[str, dict[str, Any]] = {
    "TRAVEL-MUG-16": {
        "available": 42,
        "reserved": 8,
        "warehouse": "SFO-1",
        "reorder_date": None,
    },
    "NOISE-CANCEL-BUDS": {
        "available": 0,
        "reserved": 16,
        "warehouse": "SFO-1",
        "reorder_date": "2026-06-04",
    },
    "ERGONOMIC-CHAIR": {
        "available": 7,
        "reserved": 2,
        "warehouse": "LAX-2",
        "reorder_date": None,
    },
}


@activity.defn
async def lookup_order(order_id: str) -> dict[str, Any]:
    """Look up an order by order_id and return status, customer, SKU, and support notes."""
    normalized_id = order_id.strip().upper()
    order = ORDERS.get(normalized_id)
    if order is None:
        return {
            "found": False,
            "order_id": normalized_id,
            "message": "No order matched that order_id.",
        }
    return {"found": True, "order_id": normalized_id, **order}


@activity.defn
async def check_inventory(sku: str) -> dict[str, Any]:
    """Check current sellable inventory for a SKU."""
    normalized_sku = sku.strip().upper()
    item = INVENTORY.get(normalized_sku)
    if item is None:
        return {
            "found": False,
            "sku": normalized_sku,
            "message": "No inventory record matched that SKU.",
        }
    return {"found": True, "sku": normalized_sku, **item}


@activity.defn
async def create_return_authorization(order_id: str, reason: str) -> dict[str, str]:
    """Create a return authorization for an eligible delivered order."""
    normalized_id = order_id.strip().upper()
    order = ORDERS.get(normalized_id)
    if order is None:
        return {
            "status": "rejected",
            "order_id": normalized_id,
            "message": "No order matched that order_id.",
        }
    if order["status"] != "delivered":
        return {
            "status": "rejected",
            "order_id": normalized_id,
            "message": "Only delivered orders can use self-service returns.",
        }
    timestamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
    return {
        "status": "created",
        "order_id": normalized_id,
        "return_authorization": f"RMA-{normalized_id}-{timestamp}",
        "reason": reason,
    }


@activity.defn
async def escalate_to_human(customer_id: str, issue: str) -> dict[str, str]:
    """Open a human support escalation for issues that cannot be resolved automatically."""
    normalized_customer_id = customer_id.strip().upper()
    timestamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
    return {
        "status": "created",
        "customer_id": normalized_customer_id,
        "ticket_id": f"ESC-{normalized_customer_id}-{timestamp}",
        "issue": issue,
        "next_step": "A support specialist should respond within one business day.",
    }


WORKER_ACTIVITIES = [
    lookup_order,
    check_inventory,
    create_return_authorization,
    escalate_to_human,
]
