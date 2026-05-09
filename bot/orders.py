"""
orders.py
Order placement logic for Binance Futures Testnet.
Handles MARKET, LIMIT, and STOP_MARKET order types.
"""

from typing import Dict, Optional

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger

logger = setup_logger()


def _format_order_result(order: Dict) -> str:
    """Format order response into a clean human-readable summary."""
    lines = [
        "\n" + "=" * 55,
        "  ORDER PLACED SUCCESSFULLY",
        "=" * 55,
        f"  Order ID     : {order.get('orderId', 'N/A')}",
        f"  Symbol       : {order.get('symbol', 'N/A')}",
        f"  Side         : {order.get('side', 'N/A')}",
        f"  Type         : {order.get('type', 'N/A')}",
        f"  Status       : {order.get('status', 'N/A')}",
        f"  Quantity     : {order.get('origQty', 'N/A')}",
        f"  Executed Qty : {order.get('executedQty', 'N/A')}",
    ]

    avg_price = order.get("avgPrice")
    if avg_price and float(avg_price) > 0:
        lines.append(f"  Avg Price    : ${float(avg_price):,.2f}")

    price = order.get("price")
    if price and float(price) > 0:
        lines.append(f"  Limit Price  : ${float(price):,.2f}")

    stop_price = order.get("stopPrice")
    if stop_price and float(stop_price) > 0:
        lines.append(f"  Stop Price   : ${float(stop_price):,.2f}")

    lines.append(f"  Client Order : {order.get('clientOrderId', 'N/A')}")
    lines.append(f"  Update Time  : {order.get('updateTime', 'N/A')}")
    lines.append("=" * 55)
    return "\n".join(lines)


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> Dict:
    """
    Place a MARKET order on Binance Futures Testnet.
    Executes immediately at current market price.

    Args:
        client: BinanceClient instance
        symbol: Trading pair (e.g., BTCUSDT)
        side: BUY or SELL
        quantity: Amount of base asset to trade

    Returns:
        Order response dict from Binance API
    """
    logger.info(
        "Placing MARKET %s order | Symbol: %s | Qty: %s",
        side, symbol, quantity
    )

    print(f"\n{'='*55}")
    print(f"  ORDER REQUEST SUMMARY")
    print(f"{'='*55}")
    print(f"  Type         : MARKET")
    print(f"  Symbol       : {symbol}")
    print(f"  Side         : {side}")
    print(f"  Quantity     : {quantity}")
    print(f"  Price        : Market (best available)")
    print(f"{'='*55}")

    try:
        order = client.place_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity,
        )
        logger.info("MARKET order placed successfully | OrderID: %s", order.get("orderId"))
        print(_format_order_result(order))
        print("\n  ✅ Market order placed successfully!")
        return order

    except BinanceAPIError as e:
        logger.error("MARKET order failed | Code: %s | Message: %s", e.code, e.message)
        print(f"\n  ❌ Order failed: [{e.code}] {e.message}")
        raise
    except Exception as e:
        logger.error("Unexpected error placing MARKET order: %s", e)
        print(f"\n  ❌ Unexpected error: {e}")
        raise


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict:
    """
    Place a LIMIT order on Binance Futures Testnet.
    Executes when market reaches the specified price.

    Args:
        client: BinanceClient instance
        symbol: Trading pair (e.g., BTCUSDT)
        side: BUY or SELL
        quantity: Amount of base asset to trade
        price: Limit price to execute at
        time_in_force: GTC (Good Till Cancel), IOC, FOK

    Returns:
        Order response dict from Binance API
    """
    logger.info(
        "Placing LIMIT %s order | Symbol: %s | Qty: %s | Price: %s",
        side, symbol, quantity, price
    )

    print(f"\n{'='*55}")
    print(f"  ORDER REQUEST SUMMARY")
    print(f"{'='*55}")
    print(f"  Type         : LIMIT")
    print(f"  Symbol       : {symbol}")
    print(f"  Side         : {side}")
    print(f"  Quantity     : {quantity}")
    print(f"  Limit Price  : ${price:,.2f}")
    print(f"  TimeInForce  : {time_in_force}")
    print(f"{'='*55}")

    try:
        order = client.place_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=price,
            timeInForce=time_in_force,
        )
        logger.info("LIMIT order placed successfully | OrderID: %s", order.get("orderId"))
        print(_format_order_result(order))
        print("\n  ✅ Limit order placed successfully!")
        return order

    except BinanceAPIError as e:
        logger.error("LIMIT order failed | Code: %s | Message: %s", e.code, e.message)
        print(f"\n  ❌ Order failed: [{e.code}] {e.message}")
        raise
    except Exception as e:
        logger.error("Unexpected error placing LIMIT order: %s", e)
        print(f"\n  ❌ Unexpected error: {e}")
        raise


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> Dict:
    """
    BONUS: Place a STOP_MARKET order (stop-loss trigger).
    Executes as market order when stop price is reached.

    Args:
        client: BinanceClient instance
        symbol: Trading pair
        side: BUY or SELL
        quantity: Amount to trade
        stop_price: Price that triggers the market order

    Returns:
        Order response dict from Binance API
    """
    logger.info(
        "Placing STOP_MARKET %s order | Symbol: %s | Qty: %s | StopPrice: %s",
        side, symbol, quantity, stop_price
    )

    print(f"\n{'='*55}")
    print(f"  ORDER REQUEST SUMMARY")
    print(f"{'='*55}")
    print(f"  Type         : STOP_MARKET (Bonus)")
    print(f"  Symbol       : {symbol}")
    print(f"  Side         : {side}")
    print(f"  Quantity     : {quantity}")
    print(f"  Stop Price   : ${stop_price:,.2f}")
    print(f"  Trigger      : Market order when price hits stop")
    print(f"{'='*55}")

    try:
        order = client.place_order(
            symbol=symbol,
            side=side,
            type="STOP_MARKET",
            quantity=quantity,
            stopPrice=stop_price,
        )
        logger.info("STOP_MARKET order placed | OrderID: %s", order.get("orderId"))
        print(_format_order_result(order))
        print("\n  ✅ Stop-Market order placed successfully!")
        return order

    except BinanceAPIError as e:
        logger.error("STOP_MARKET order failed | Code: %s | Message: %s", e.code, e.message)
        print(f"\n  ❌ Order failed: [{e.code}] {e.message}")
        raise
    except Exception as e:
        logger.error("Unexpected error placing STOP_MARKET order: %s", e)
        print(f"\n  ❌ Unexpected error: {e}")
        raise
