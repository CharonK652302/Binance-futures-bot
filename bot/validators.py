"""
validators.py
Input validation for trading bot CLI arguments.
"""

from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """Validate and normalize trading symbol."""
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    if len(symbol) < 5:
        raise ValidationError(f"Symbol '{symbol}' seems too short. Example: BTCUSDT")
    if not symbol.endswith("USDT") and not symbol.endswith("BUSD"):
        raise ValidationError(
            f"Symbol '{symbol}' must end with USDT or BUSD for USDT-M Futures. "
            f"Example: BTCUSDT, ETHUSDT"
        )
    return symbol


def validate_side(side: str) -> str:
    """Validate order side."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate order quantity."""
    if quantity is None:
        raise ValidationError("Quantity is required.")
    if quantity <= 0:
        raise ValidationError(f"Quantity must be positive. Got: {quantity}")
    if quantity > 1_000_000:
        raise ValidationError(f"Quantity {quantity} seems unreasonably large. Please double-check.")
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """Validate price — required for LIMIT and STOP_MARKET orders."""
    if order_type == "MARKET":
        if price is not None:
            # Warn but don't fail — just ignore for market orders
            pass
        return None

    if order_type in ("LIMIT", "STOP_MARKET"):
        if price is None or price <= 0:
            raise ValidationError(
                f"Price is required and must be positive for {order_type} orders."
            )
        return price

    return price


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Run all validations and return a clean validated params dict.
    Raises ValidationError on first failure.
    """
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type.strip().upper()),
    }
