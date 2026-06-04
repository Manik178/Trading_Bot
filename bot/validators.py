"""
Input validators for the trading bot.

All validation functions raise ValidationError with descriptive messages
so the CLI layer can report issues clearly to the user.
"""


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


# Supported values
VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise a trading symbol.

    Args:
        symbol: Trading pair symbol (e.g. 'btcusdt').

    Returns:
        Upper-cased symbol string.

    Raises:
        ValidationError: If symbol is empty or contains non-alphanumeric chars.
    """
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol cannot be empty.")
    symbol = symbol.strip().upper()
    if not symbol.isalnum():
        raise ValidationError(
            f"Symbol '{symbol}' is invalid — must contain only letters and digits (e.g. BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL'.

    Returns:
        Upper-cased side string.

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Side '{side}' is invalid — must be one of: {', '.join(VALID_SIDES)}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'.

    Returns:
        Upper-cased, underscore-normalised order type string.

    Raises:
        ValidationError: If order type is not supported.
    """
    order_type = order_type.strip().upper().replace("-", "_").replace(" ", "_")
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Order type '{order_type}' is invalid — must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Number of units to trade.

    Returns:
        The validated quantity.

    Raises:
        ValidationError: If quantity is not positive.
    """
    if quantity is None or quantity <= 0:
        raise ValidationError(
            f"Quantity must be a positive number, got: {quantity}."
        )
    return quantity


def validate_price(price: float | None, order_type: str) -> float | None:
    """
    Validate price (required for LIMIT and STOP_LIMIT orders).

    Args:
        price: Limit price.
        order_type: The order type (already validated).

    Returns:
        The validated price, or None for MARKET orders.

    Raises:
        ValidationError: If price is missing/invalid for LIMIT or STOP_LIMIT.
    """
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None or price <= 0:
            raise ValidationError(
                f"Price is required and must be positive for {order_type} orders, got: {price}."
            )
    return price


def validate_stop_price(stop_price: float | None, order_type: str) -> float | None:
    """
    Validate stop price (required for STOP_LIMIT orders).

    Args:
        stop_price: The trigger/stop price.
        order_type: The order type (already validated).

    Returns:
        The validated stop price, or None for non-STOP_LIMIT orders.

    Raises:
        ValidationError: If stop price is missing/invalid for STOP_LIMIT.
    """
    if order_type == "STOP_LIMIT":
        if stop_price is None or stop_price <= 0:
            raise ValidationError(
                f"Stop price is required and must be positive for STOP_LIMIT orders, got: {stop_price}."
            )
    return stop_price


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> dict:
    """
    Validate all order parameters in one call.

    Returns:
        A dict of validated, normalised parameters ready for the API client.

    Raises:
        ValidationError: On any invalid input.
    """
    validated_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_type),
        "stop_price": validate_stop_price(stop_price, validated_type),
    }
