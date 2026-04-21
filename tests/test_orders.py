from decimal import Decimal

from trading_bot.bot.orders import OrderService


class DummyClient:
    def __init__(self) -> None:
        self.last_payload = None

    def place_order(self, params):
        self.last_payload = params
        return {
            "orderId": 12345,
            "status": "NEW",
            "executedQty": "0",
            "avgPrice": "0.00",
        }


def test_build_market_order_request():
    service = OrderService(DummyClient())

    request = service.build_order_request(
        symbol="btcusdt",
        side="buy",
        order_type="market",
        quantity="0.01",
    )

    assert request.symbol == "BTCUSDT"
    assert request.side == "BUY"
    assert request.order_type == "MARKET"
    assert request.quantity == Decimal("0.01")
    assert request.price is None


def test_place_limit_order_builds_expected_payload():
    client = DummyClient()
    service = OrderService(client)
    request = service.build_order_request(
        symbol="BTCUSDT",
        side="SELL",
        order_type="LIMIT",
        quantity="0.005",
        price="95000",
    )

    response = service.place_order(request)

    assert client.last_payload == {
        "symbol": "BTCUSDT",
        "side": "SELL",
        "type": "LIMIT",
        "quantity": "0.005",
        "newOrderRespType": "RESULT",
        "price": "95000",
        "timeInForce": "GTC",
    }
    assert response["orderId"] == 12345


def test_place_stop_market_order_builds_expected_payload():
    client = DummyClient()
    service = OrderService(client)
    request = service.build_order_request(
        symbol="BTCUSDT",
        side="SELL",
        order_type="STOP_MARKET",
        quantity="0.005",
        stop_price="85000",
    )

    service.place_order(request)

    assert client.last_payload == {
        "symbol": "BTCUSDT",
        "side": "SELL",
        "type": "STOP_MARKET",
        "quantity": "0.005",
        "newOrderRespType": "RESULT",
        "stopPrice": "85000",
        "workingType": "MARK_PRICE",
    }

