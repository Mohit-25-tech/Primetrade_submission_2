"""Order placement service layer."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from .client import BinanceFuturesTestnetClient
from .validators import (
    normalize_order_type,
    normalize_side,
    normalize_symbol,
    parse_positive_decimal,
    validate_price_requirements,
)


@dataclass(slots=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal | None = None
    stop_price: Decimal | None = None
    time_in_force: str = "GTC"


class OrderService:
    """Business logic layer for validating and placing orders."""

    def __init__(self, client: BinanceFuturesTestnetClient) -> None:
        self.client = client
        self.logger = logging.getLogger(self.__class__.__name__)

    def build_order_request(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str | float | int,
        price: str | float | int | None = None,
        stop_price: str | float | int | None = None,
    ) -> OrderRequest:
        normalized_type = normalize_order_type(order_type)
        normalized_price, normalized_stop_price = validate_price_requirements(
            normalized_type, price, stop_price
        )
        return OrderRequest(
            symbol=normalize_symbol(symbol),
            side=normalize_side(side),
            order_type=normalized_type,
            quantity=parse_positive_decimal(quantity, "Quantity"),
            price=normalized_price,
            stop_price=normalized_stop_price,
        )

    def place_order(self, order_request: OrderRequest) -> dict[str, Any]:
        params: dict[str, Any] = {
            "symbol": order_request.symbol,
            "side": order_request.side,
            "type": order_request.order_type,
            "quantity": self._decimal_to_str(order_request.quantity),
            "newOrderRespType": "RESULT",
        }

        if order_request.order_type == "LIMIT":
            params["price"] = self._decimal_to_str(order_request.price)
            params["timeInForce"] = order_request.time_in_force

        if order_request.order_type == "STOP_MARKET":
            params["stopPrice"] = self._decimal_to_str(order_request.stop_price)
            params["workingType"] = "MARK_PRICE"

        self.logger.info("Submitting order | params=%s", params)
        return self.client.place_order(params)

    @staticmethod
    def _decimal_to_str(value: Decimal | None) -> str:
        if value is None:
            raise ValueError("Expected a Decimal value but received None.")
        return format(value.normalize(), "f")

