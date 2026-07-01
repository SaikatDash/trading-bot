"""Order construction and placement logic."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from .validators import validate_order_inputs


def build_order_payload(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
    stop_price: str | None = None,
) -> dict[str, Any]:
    inputs = validate_order_inputs(symbol, side, order_type, quantity, price, stop_price)

    payload: dict[str, Any] = {
        "symbol": inputs["symbol"],
        "side": inputs["side"],
        "type": inputs["order_type"],
        "quantity": inputs["quantity"],
    }

    if inputs["order_type"] in {"LIMIT", "STOP"}:
        payload["price"] = inputs["price"]
        payload["timeInForce"] = "GTC"

    if inputs["order_type"] == "STOP":
        payload["stopPrice"] = inputs["stop_price"]
        payload["workingType"] = "MARK_PRICE"

    return payload


class OrderService:
    def __init__(self, client) -> None:
        self.client = client

    def place_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self.client.place_order(payload)


def compact_order_response(response: dict[str, Any]) -> dict[str, Any]:
    keys = ["orderId", "symbol", "side", "type", "status", "executedQty", "avgPrice", "price"]
    compact = {key: response.get(key) for key in keys if key in response}

    if "avgPrice" not in compact and Decimal(str(response.get("executedQty", "0"))) == 0:
        compact["avgPrice"] = "0.00000"

    return compact


def dry_run_response(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "orderId": "DRY-RUN",
        "symbol": payload["symbol"],
        "side": payload["side"],
        "type": payload["type"],
        "status": "VALIDATED_NOT_SENT",
        "executedQty": "0",
        "avgPrice": "0.00000",
        "price": str(payload.get("price", "0")),
    }
