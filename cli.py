"""
cli.py
CLI entry point for the Binance Futures Testnet Trading Bot.
Uses argparse for structured, validated command-line input.
"""

import argparse
import os
import sys
from typing import Optional

from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger
from bot.orders import place_limit_order, place_market_order, place_stop_market_order
from bot.validators import ValidationError, validate_all

load_dotenv()
logger = setup_logger()

BANNER = """
╔══════════════════════════════════════════════════════╗
║     Binance Futures Testnet — Trading Bot v1.0       ║
║     USDT-M Perpetual Futures                         ║
╚══════════════════════════════════════════════════════╝
"""


def get_client() -> BinanceClient:
    """Load API credentials from environment and create client."""
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print("\n❌ ERROR: Missing API credentials.")
        print("   Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file.")
        print("   Get testnet credentials at: https://testnet.binancefuture.com")
        logger.error("Missing BINANCE_API_KEY or BINANCE_API_SECRET in environment.")
        sys.exit(1)

    return BinanceClient(api_key=api_key, api_secret=api_secret)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot — Place MARKET, LIMIT, and STOP orders.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2500

  # Stop-Market (bonus)
  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --price 85000

  # Check account balance
  python cli.py --balance

  # Check open orders
  python cli.py --open-orders --symbol BTCUSDT
        """,
    )

    # ── Order Parameters ─────────────────────────────────────────────
    order_group = parser.add_argument_group("Order Parameters")
    order_group.add_argument(
        "--symbol", "-s",
        type=str,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)",
    )
    order_group.add_argument(
        "--side",
        type=str,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    order_group.add_argument(
        "--type", "-t",
        dest="order_type",
        type=str,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET (bonus)",
    )
    order_group.add_argument(
        "--quantity", "-q",
        type=float,
        help="Quantity of base asset to trade",
    )
    order_group.add_argument(
        "--price", "-p",
        type=float,
        default=None,
        help="Price (required for LIMIT; used as stop price for STOP_MARKET)",
    )
    order_group.add_argument(
        "--tif",
        type=str,
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time-in-force for LIMIT orders (default: GTC)",
    )

    # ── Utility Commands ─────────────────────────────────────────────
    util_group = parser.add_argument_group("Utility Commands")
    util_group.add_argument(
        "--balance",
        action="store_true",
        help="Show current USDT balance",
    )
    util_group.add_argument(
        "--open-orders",
        action="store_true",
        help="List open orders (optionally filtered by --symbol)",
    )
    util_group.add_argument(
        "--price-check",
        action="store_true",
        help="Get current mark price for --symbol",
    )
    util_group.add_argument(
        "--ping",
        action="store_true",
        help="Test connectivity to Binance Testnet",
    )

    return parser


def handle_utility_commands(args: argparse.Namespace, client: BinanceClient) -> bool:
    """
    Handle utility commands (--balance, --ping, etc.).
    Returns True if a utility command was handled.
    """
    if args.ping:
        print("\n🔌 Testing connectivity to Binance Futures Testnet...")
        ok = client.ping()
        print("✅ Connected successfully!" if ok else "❌ Connection failed.")
        return True

    if args.balance:
        print("\n💰 Fetching account balance...")
        try:
            balance = client.get_balance()
            print(f"\n  USDT Available Balance: ${balance:,.2f}")
            logger.info("Balance check: $%.2f USDT available", balance)
        except Exception as e:
            print(f"\n❌ Failed to fetch balance: {e}")
            logger.error("Balance check failed: %s", e)
        return True

    if args.price_check:
        if not args.symbol:
            print("\n❌ --symbol is required for --price-check")
            return True
        try:
            price = client.get_price(args.symbol.upper())
            print(f"\n  {args.symbol.upper()} Mark Price: ${price:,.2f}")
            logger.info("Price check: %s = $%.2f", args.symbol.upper(), price)
        except Exception as e:
            print(f"\n❌ Failed to fetch price: {e}")
            logger.error("Price check failed: %s", e)
        return True

    if args.open_orders:
        print("\n📋 Fetching open orders...")
        try:
            symbol = args.symbol.upper() if args.symbol else None
            orders = client.get_open_orders(symbol=symbol)
            if not orders:
                print("  No open orders found.")
            else:
                print(f"\n  Found {len(orders)} open order(s):\n")
                for o in orders:
                    print(
                        f"  [{o['orderId']}] {o['symbol']} | {o['side']} | "
                        f"{o['type']} | Qty: {o['origQty']} | "
                        f"Price: {o.get('price', 'N/A')} | Status: {o['status']}"
                    )
            logger.info("Open orders fetched: %d orders", len(orders))
        except Exception as e:
            print(f"\n❌ Failed to fetch open orders: {e}")
            logger.error("Open orders fetch failed: %s", e)
        return True

    return False


def main():
    """Main CLI entry point."""
    print(BANNER)

    parser = build_parser()
    args = parser.parse_args()

    # If no arguments given, show help
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    logger.info("=" * 60)
    logger.info("Trading Bot started | args: %s", vars(args))

    # Create client
    client = get_client()

    # Handle utility commands first
    if handle_utility_commands(args, client):
        return

    # ── Order Placement ──────────────────────────────────────────────
    # Validate required args for order placement
    required = ["symbol", "side", "order_type", "quantity"]
    missing = [r for r in required if not getattr(args, r, None)]
    if missing:
        print(f"\n❌ Missing required arguments for order placement: {', '.join('--' + m.replace('_', '-') for m in missing)}")
        print("   Run with --help to see usage examples.")
        sys.exit(1)

    # Validate all inputs
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as e:
        print(f"\n❌ Validation Error: {e}")
        logger.error("Validation failed: %s", e)
        sys.exit(1)

    logger.info(
        "Order validated | Symbol: %s | Side: %s | Type: %s | Qty: %s | Price: %s",
        params["symbol"], params["side"], params["order_type"],
        params["quantity"], params["price"]
    )

    # Place the order
    try:
        if params["order_type"] == "MARKET":
            place_market_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
            )

        elif params["order_type"] == "LIMIT":
            place_limit_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                price=params["price"],
                time_in_force=args.tif,
            )

        elif params["order_type"] == "STOP_MARKET":
            place_stop_market_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                stop_price=params["price"],
            )

    except ValidationError as e:
        print(f"\n❌ Validation Error: {e}")
        logger.error("Validation error during order: %s", e)
        sys.exit(1)

    except BinanceAPIError as e:
        print(f"\n❌ Binance API Error [{e.code}]: {e.message}")
        logger.error("API error: [%s] %s", e.code, e.message)
        sys.exit(1)

    except (ConnectionError, TimeoutError) as e:
        print(f"\n❌ Network Error: {e}")
        logger.error("Network error: %s", e)
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        logger.exception("Unexpected error occurred")
        sys.exit(1)

    logger.info("Trading Bot session completed successfully.")


if __name__ == "__main__":
    main()
