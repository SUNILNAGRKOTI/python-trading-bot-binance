"""
Binance Futures API client.
"""

import os
import time
import hmac
import hashlib
from typing import Optional, Dict, Any
from urllib.parse import urlencode

import requests

from .logging_config import get_logger


class BinanceAPIError(Exception):
    """Raised when API returns an error."""
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"API Error [{code}]: {message}")


class BinanceFuturesClient:
    """Binance Futures Testnet API client."""
    
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """
        Initialize client with API credentials.
        
        Args:
            api_key: Binance API key (or set BINANCE_API_KEY env var)
            api_secret: Binance API secret (or set BINANCE_API_SECRET env var)
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        
        if not self.api_key or not self.api_secret:
            raise ValueError("API credentials required. Set BINANCE_API_KEY and BINANCE_API_SECRET")
        
        self.logger = get_logger("client")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        
        # Validate credentials
        self._test_connection()
    
    def _test_connection(self):
        """Test API connection."""
        self.logger.info("Validating API credentials...")
        self.get_server_time()
        self.logger.info("API credentials validated")
    
    def _sign(self, params: Dict[str, Any]) -> str:
        """Generate HMAC signature for authenticated requests."""
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = 5000
        
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        
        params["signature"] = signature
        return params
    
    def _request(self, method: str, endpoint: str, params: Optional[Dict] = None, signed: bool = False) -> Dict:
        """
        Make HTTP request to Binance API.
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint path
            params: Request parameters
            signed: Whether request needs authentication
            
        Returns:
            API response as dictionary
        """
        params = params or {}
        url = f"{self.BASE_URL}{endpoint}"
        
        if signed:
            params = self._sign(params)
        
        self.logger.info(f"API Request: {method} {endpoint}")
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                timeout=30
            )
            
            data = response.json()
            
            if response.status_code != 200:
                error_code = data.get("code", response.status_code)
                error_msg = data.get("msg", "Unknown error")
                self.logger.error(f"API Error: {error_code} - {error_msg}")
                raise BinanceAPIError(error_code, error_msg)
            
            self.logger.info(f"API Response: {response.status_code}")
            return data
            
        except requests.Timeout:
            self.logger.error("Request timeout")
            raise BinanceAPIError(-1, "Request timeout")
        except requests.ConnectionError:
            self.logger.error("Connection failed")
            raise BinanceAPIError(-1, "Connection failed")
    
    def get_server_time(self) -> Dict:
        """Get server time."""
        return self._request("GET", "/fapi/v1/time")
    
    def get_balance(self) -> list:
        """Get account balance."""
        return self._request("GET", "/fapi/v2/balance", signed=True)
    
    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """Get open orders."""
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "/fapi/v1/openOrders", params=params, signed=True)
    
    def get_positions(self) -> list:
        """Get current positions."""
        return self._request("GET", "/fapi/v2/positionRisk", signed=True)
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None
    ) -> Dict:
        """
        Place an order.
        
        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            order_type: 'MARKET' or 'LIMIT'
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            
        Returns:
            Order response from API
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        
        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price is required for LIMIT orders")
            params["price"] = price
            params["timeInForce"] = "GTC"
        
        self.logger.info(f"Placing {side} {order_type} order: {quantity} {symbol}")
        
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
    
    def query_order(self, symbol: str, order_id: int) -> Dict:
        """Query order by ID."""
        params = {"symbol": symbol, "orderId": order_id}
        return self._request("GET", "/fapi/v1/order", params=params, signed=True)
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict:
        """Cancel an order."""
        params = {"symbol": symbol, "orderId": order_id}
        self.logger.info(f"Cancelling order {order_id}")
        return self._request("DELETE", "/fapi/v1/order", params=params, signed=True)
    
    def close(self):
        """Close HTTP session."""
        self.session.close()
        self.logger.info("Client session closed")
