"""
Input validation for order parameters.
"""

from enum import Enum
from typing import Optional


class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class ValidationError(Exception):
    """Raised when input validation fails."""
    pass


def validate_symbol(symbol: str) -> str:
    """Validate trading symbol format."""
    if not symbol:
        raise ValidationError("Symbol is required")
    
    symbol = symbol.strip().upper()
    
    if not symbol.endswith("USDT"):
        raise ValidationError(f"Invalid symbol '{symbol}'. Expected format: BTCUSDT")
    
    return symbol


def validate_side(side: str) -> OrderSide:
    """Validate order side."""
    if not side:
        raise ValidationError("Side is required (BUY or SELL)")
    
    side = side.strip().upper()
    
    try:
        return OrderSide(side)
    except ValueError:
        raise ValidationError(f"Invalid side '{side}'. Must be BUY or SELL")


def validate_order_type(order_type: str) -> OrderType:
    """Validate order type."""
    if not order_type:
        raise ValidationError("Order type is required (MARKET or LIMIT)")
    
    order_type = order_type.strip().upper()
    
    try:
        return OrderType(order_type)
    except ValueError:
        raise ValidationError(f"Invalid order type '{order_type}'. Must be MARKET or LIMIT")


def validate_quantity(quantity: str) -> float:
    """Validate order quantity."""
    if not quantity:
        raise ValidationError("Quantity is required")
    
    try:
        qty = float(quantity)
    except ValueError:
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a number")
    
    if qty <= 0:
        raise ValidationError("Quantity must be greater than 0")
    
    return qty


def validate_price(price: str, required: bool = True) -> Optional[float]:
    """Validate order price."""
    if not price:
        if required:
            raise ValidationError("Price is required for LIMIT orders")
        return None
    
    try:
        price_val = float(price)
    except ValueError:
        raise ValidationError(f"Invalid price '{price}'. Must be a number")
    
    if price_val <= 0:
        raise ValidationError("Price must be greater than 0")
    
    return price_val


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None
) -> dict:
    """
    Validate all order parameters.
    
    Returns:
        Dictionary with validated parameters
        
    Raises:
        ValidationError: If any parameter is invalid
    """
    validated = {}
    errors = []
    
    try:
        validated["symbol"] = validate_symbol(symbol)
    except ValidationError as e:
        errors.append(str(e))
    
    try:
        validated["side"] = validate_side(side)
    except ValidationError as e:
        errors.append(str(e))
    
    try:
        validated["order_type"] = validate_order_type(order_type)
    except ValidationError as e:
        errors.append(str(e))
    
    try:
        validated["quantity"] = validate_quantity(quantity)
    except ValidationError as e:
        errors.append(str(e))
    
    # Price is required for LIMIT orders
    try:
        price_required = validated.get("order_type") == OrderType.LIMIT
        validated["price"] = validate_price(price, required=price_required)
    except ValidationError as e:
        errors.append(str(e))
    
    if errors:
        raise ValidationError("\n".join(errors))
    
    return validated
