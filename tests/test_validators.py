import pytest

from trading_bot.bot.exceptions import ValidationError
from trading_bot.bot.validators import (
    normalize_order_type,
    normalize_side,
    normalize_symbol,
    parse_positive_decimal,
    validate_price_requirements,
)


def test_normalize_symbol_uppercases_and_validates_suffix():
    assert normalize_symbol("btcusdt") == "BTCUSDT"


def test_normalize_side_rejects_invalid_value():
    with pytest.raises(ValidationError, match="Side must be BUY or SELL"):
        normalize_side("hold")


def test_normalize_order_type_accepts_bonus_order():
    assert normalize_order_type("stop_market") == "STOP_MARKET"


def test_parse_positive_decimal_rejects_zero():
    with pytest.raises(ValidationError, match="greater than 0"):
        parse_positive_decimal("0", "Quantity")


def test_limit_order_requires_price():
    with pytest.raises(ValidationError, match="Price is required for LIMIT orders"):
        validate_price_requirements("LIMIT", None, None)


def test_stop_market_order_requires_stop_price():
    with pytest.raises(
        ValidationError,
        match="Stop price is required for STOP_MARKET orders",
    ):
        validate_price_requirements("STOP_MARKET", None, None)

