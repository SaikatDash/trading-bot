"""Command line interface for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .client import BinanceCredentials, BinanceFuturesClient, TESTNET_BASE_URL
from .exceptions import BinanceAPIError, ConfigurationError, TradingBotError, ValidationError
from .logging_config import LOG_FILE, setup_logging
from .orders import OrderService, build_order_payload, compact_order_response, dry_run_response


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place Binance Futures Testnet market, limit, and stop-limit orders.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    order_parser = subparsers.add_parser("order", help="Place an order on USDT-M Futures Testnet")
    order_parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    order_parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    order_parser.add_argument(
        "--type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP", "market", "limit", "stop"],
        help="Order type. STOP is a stop-limit order.",
    )
    order_parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    order_parser.add_argument("--price", help="Required for LIMIT and STOP orders")
    order_parser.add_argument("--stop-price", help="Required for STOP orders")
    order_parser.add_argument("--base-url", default=TESTNET_BASE_URL)
    order_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print the request without calling Binance.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = create_parser()
    args = parser.parse_args(argv)
    logger = setup_logging()

    try:
        payload = build_order_payload(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
        print_request_summary(payload, dry_run=args.dry_run)
        logger.info("Order request summary %s", json.dumps(_serializable(payload)))

        if args.dry_run:
            response = dry_run_response(payload)
        else:
            credentials = BinanceCredentials.from_environment()
            client = BinanceFuturesClient(credentials, logger=logger, base_url=args.base_url)
            response = OrderService(client).place_order(payload)

        print_response_details(response)
        logger.info("Order completed %s", json.dumps(_serializable(compact_order_response(response))))
        print(f"\nSuccess. Log file: {LOG_FILE}")
        return 0

    except (ValidationError, ConfigurationError, BinanceAPIError) as exc:
        logger.error("Order failed: %s", exc)
        print(f"\nFailure: {exc}", file=sys.stderr)
        print(f"Log file: {LOG_FILE}", file=sys.stderr)
        return 1
    except TradingBotError as exc:
        logger.exception("Unexpected trading bot error")
        print(f"\nFailure: {exc}", file=sys.stderr)
        return 1


def print_request_summary(payload: dict[str, Any], dry_run: bool = False) -> None:
    mode = "DRY RUN" if dry_run else "LIVE TESTNET"
    print(f"\nOrder request summary ({mode})")
    print("-" * 36)
    for key, value in _serializable(payload).items():
        print(f"{key:12}: {value}")


def print_response_details(response: dict[str, Any]) -> None:
    print("\nOrder response details")
    print("-" * 36)
    for key, value in compact_order_response(response).items():
        print(f"{key:12}: {value}")


def _serializable(payload: dict[str, Any]) -> dict[str, str]:
    return {key: str(value) for key, value in payload.items()}


if __name__ == "__main__":
    raise SystemExit(main())
