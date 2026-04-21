"""CLI entry point for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from typing import Any

try:
    from .bot.client import BinanceFuturesTestnetClient
    from .bot.exceptions import (
        BinanceAPIError,
        NetworkError,
        TradingBotError,
        ValidationError,
    )
    from .bot.logging_config import configure_logging
    from .bot.orders import OrderService
except ImportError:  # Support direct script execution: python trading_bot/cli.py
    from bot.client import BinanceFuturesTestnetClient
    from bot.exceptions import (
        BinanceAPIError,
        NetworkError,
        TradingBotError,
        ValidationError,
    )
    from bot.logging_config import configure_logging
    from bot.orders import OrderService


def load_dotenv_file(env_path: str = ".env") -> None:
    """Load simple KEY=VALUE pairs from a local .env file if present."""
    if not os.path.exists(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place Binance Futures Testnet orders from the command line."
    )
    parser.add_argument("--symbol", required=True, help="Trading symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--order-type",
        required=True,
        dest="order_type",
        help="MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Price for LIMIT orders")
    parser.add_argument(
        "--stop-price",
        dest="stop_price",
        help="Stop price for STOP_MARKET orders",
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY"),
        help="Binance API key. Defaults to BINANCE_API_KEY env var.",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="Binance API secret. Defaults to BINANCE_API_SECRET env var.",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com"),
        help="Binance Futures Testnet base URL.",
    )
    parser.add_argument(
        "--ping",
        action="store_true",
        help="Ping Binance before placing the order.",
    )
    return parser


def print_order_summary(args: argparse.Namespace) -> None:
    print("Order Request Summary")
    print(f"  Symbol: {args.symbol}")
    print(f"  Side: {args.side}")
    print(f"  Order Type: {args.order_type}")
    print(f"  Quantity: {args.quantity}")
    if args.price is not None:
        print(f"  Price: {args.price}")
    if args.stop_price is not None:
        print(f"  Stop Price: {args.stop_price}")


def print_order_response(response: dict[str, Any]) -> None:
    print("\nOrder Response Details")
    print(f"  Order ID: {response.get('orderId')}")
    print(f"  Status: {response.get('status')}")
    print(f"  Executed Quantity: {response.get('executedQty')}")
    avg_price = response.get("avgPrice") or response.get("price")
    print(f"  Average Price: {avg_price}")


def validate_credentials(api_key: str | None, api_secret: str | None) -> None:
    if not api_key or not api_secret:
        raise ValidationError(
            "API credentials are required. Provide --api-key/--api-secret or set "
            "BINANCE_API_KEY and BINANCE_API_SECRET."
        )


def main() -> int:
    load_dotenv_file()
    configure_logging()
    logger = logging.getLogger("cli")
    parser = build_parser()
    args = parser.parse_args()

    try:
        validate_credentials(args.api_key, args.api_secret)
        client = BinanceFuturesTestnetClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
            base_url=args.base_url,
        )

        if args.ping:
            client.ping()

        order_service = OrderService(client)
        order_request = order_service.build_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
        print_order_summary(args)

        response = order_service.place_order(order_request)
        print_order_response(response)
        print("\nSuccess: order submitted successfully.")
        logger.info("Order completed successfully | order_id=%s", response.get("orderId"))
        return 0

    except ValidationError as exc:
        logger.error("Validation failed | error=%s", exc)
        print(f"Validation error: {exc}", file=sys.stderr)
        return 2
    except BinanceAPIError as exc:
        logger.error("Binance API error | error=%s", exc)
        print(f"Binance API error: {exc}", file=sys.stderr)
        return 3
    except NetworkError as exc:
        logger.error("Network error | error=%s", exc)
        print(f"Network error: {exc}", file=sys.stderr)
        return 4
    except TradingBotError as exc:
        logger.error("Unhandled trading bot error | error=%s", exc)
        print(f"Application error: {exc}", file=sys.stderr)
        return 5
    except Exception as exc:  # pragma: no cover
        logger.exception("Unexpected error.")
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
