"""Validation utilities for CLI input."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


def normalize_symbol(symbol: str) -> str:
    cleaned = (symbol or "").strip().upper()
    if not cleaned:
        raise ValidationError("Symbol is required.")
    if not cleaned.endswith("USDT"):
        raise ValidationError("Only USDT-margined symbols are supported, e.g. BTCUSDT.")
    return cleaned


def normalize_side(side: str) -> str:
    cleaned = (side or "").strip().upper()
    if cleaned not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return cleaned


def normalize_order_type(order_type: str) -> str:
    cleaned = (order_type or "").strip().upper()
    if cleaned not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET, LIMIT, or STOP_MARKET.")
    return cleaned


def parse_positive_decimal(value: str | float | int, field_name: str) -> Decimal:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid number.") from None

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")

    return decimal_value


def validate_price_requirements(
    order_type: str,
    price: str | float | int | None,
    stop_price: str | float | int | None,
) -> tuple[Decimal | None, Decimal | None]:
    normalized_type = normalize_order_type(order_type)

    normalized_price = None
    normalized_stop_price = None

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        normalized_price = parse_positive_decimal(price, "Price")
    elif price is not None:
        normalized_price = parse_positive_decimal(price, "Price")

    if normalized_type == "STOP_MARKET":
        if stop_price is None:
            raise ValidationError("Stop price is required for STOP_MARKET orders.")
        normalized_stop_price = parse_positive_decimal(stop_price, "Stop price")
    elif stop_price is not None:
        normalized_stop_price = parse_positive_decimal(stop_price, "Stop price")

    return normalized_price, normalized_stop_price

