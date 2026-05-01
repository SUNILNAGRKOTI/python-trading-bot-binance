"""
Binance Futures Trading Bot

A simple trading bot for Binance Futures Testnet.
"""

from .client import BinanceFuturesClient, BinanceAPIError
from .orders import OrderManager, print_order_summary
from .validators import OrderSide, OrderType, ValidationError

__version__ = "1.0.0"
