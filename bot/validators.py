"""Input validation helpers for order commands."""

from decimal import Decimal, InvalidOperation
import re

from .exceptions import ValidationError


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


def normalize_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise ValidationError("Symbol must be 5-20 uppercase letters/numbers, e.g. BTCUSDT.")
    if not symbol.endswith("USDT"):
        raise ValidationError("This bot is limited to USDT-M futures symbols, e.g. BTCUSDT.")
    return symbol


def normalize_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return side


def normalize_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET, LIMIT, or STOP.")
    return order_type


def positive_decimal(value: str, field_name: str) -> Decimal:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid decimal number.") from None

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")
    return decimal_value


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
    stop_price: str | None = None,
) -> dict:
    normalized_type = normalize_order_type(order_type)
    normalized = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "order_type": normalized_type,
        "quantity": positive_decimal(quantity, "Quantity"),
    }

    if normalized_type in {"LIMIT", "STOP"}:
        if price is None:
            raise ValidationError("Price is required for LIMIT and STOP orders.")
        normalized["price"] = positive_decimal(price, "Price")

    if normalized_type == "STOP":
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP orders.")
        normalized["stop_price"] = positive_decimal(stop_price, "Stop price")

    if normalized_type == "MARKET" and price is not None:
        raise ValidationError("Price should not be provided for MARKET orders.")

    return normalized

