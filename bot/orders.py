"""
Order management logic.
"""

from datetime import datetime
from typing import Dict, Any

from .client import BinanceFuturesClient, BinanceAPIError
from .validators import validate_order_params, ValidationError
from .logging_config import get_logger


class OrderManager:
    """Manages order placement and tracking."""
    
    def __init__(self, client: BinanceFuturesClient):
        self.client = client
        self.logger = get_logger("orders")
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str = None
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            order_type: 'MARKET' or 'LIMIT'
            quantity: Order quantity as string
            price: Order price as string (required for LIMIT)
            
        Returns:
            Order response from API
            
        Raises:
            ValidationError: If input validation fails
            BinanceAPIError: If API request fails
        """
        # Validate inputs
        validated = validate_order_params(symbol, side, order_type, quantity, price)
        
        # Log order request
        self.logger.info(
            f"Order Request: {validated['side'].value} {validated['quantity']} "
            f"{validated['symbol']} ({validated['order_type'].value})"
        )
        
        # Place order
        response = self.client.place_order(
            symbol=validated["symbol"],
            side=validated["side"].value,
            order_type=validated["order_type"].value,
            quantity=validated["quantity"],
            price=validated.get("price")
        )
        
        # Log response
        self.logger.info(f"Order placed: ID={response.get('orderId')}, Status={response.get('status')}")
        
        return response
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Query order status."""
        self.logger.info(f"Querying order {order_id}")
        return self.client.query_order(symbol, order_id)
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an order."""
        return self.client.cancel_order(symbol, order_id)


def print_order_summary(response: Dict[str, Any]):
    """Print formatted order summary."""
    print("\n" + "=" * 60)
    print("ORDER SUMMARY")
    print("=" * 60)
    
    print(f"\nSymbol:       {response.get('symbol', 'N/A')}")
    print(f"Side:         {response.get('side', 'N/A')}")
    print(f"Type:         {response.get('type', 'N/A')}")
    print(f"Status:       {response.get('status', 'N/A')}")
    print(f"Order ID:     {response.get('orderId', 'N/A')}")
    print(f"Client ID:    {response.get('clientOrderId', 'N/A')}")
    print(f"Quantity:     {response.get('origQty', 'N/A')}")
    print(f"Executed:     {response.get('executedQty', 'N/A')}")
    
    if response.get('avgPrice'):
        print(f"Avg Price:    {response.get('avgPrice')}")
    
    if response.get('price'):
        print(f"Limit Price:  {response.get('price')}")
    
    # Status message
    print("\n" + "-" * 60)
    if response.get('status') in ['FILLED', 'NEW', 'PARTIALLY_FILLED']:
        print("✅ Order placed successfully!")
    else:
        print(f"⚠️ Order status: {response.get('status')}")
    
    print("=" * 60 + "\n")
