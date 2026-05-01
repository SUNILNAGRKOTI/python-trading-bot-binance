#!/usr/bin/env python3
"""
Binance Futures Trading Bot CLI

Command-line interface for placing orders on Binance Futures Testnet.
"""

import argparse
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot import BinanceFuturesClient, OrderManager, BinanceAPIError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import print_order_summary


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Trading Bot - Place orders on Testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000

  Check balance:
    python cli.py --balance
        """
    )
    
    # Order arguments
    order_group = parser.add_argument_group("Order Placement")
    order_group.add_argument("--symbol", "-s", help="Trading pair (e.g., BTCUSDT)")
    order_group.add_argument("--side", choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    order_group.add_argument("--type", "-t", choices=["MARKET", "LIMIT", "market", "limit"], help="Order type")
    order_group.add_argument("--quantity", "-q", help="Order quantity")
    order_group.add_argument("--price", "-p", help="Order price (required for LIMIT orders)")
    
    # Account arguments
    account_group = parser.add_argument_group("Account Queries")
    account_group.add_argument("--balance", "-b", action="store_true", help="Query account balance")
    account_group.add_argument("--open-orders", "-o", action="store_true", help="Query open orders")
    account_group.add_argument("--positions", action="store_true", help="Query current positions")
    
    # Order management
    manage_group = parser.add_argument_group("Order Management")
    manage_group.add_argument("--cancel-order", type=int, metavar="ORDER_ID", help="Cancel order by ID")
    manage_group.add_argument("--query-order", type=int, metavar="ORDER_ID", help="Query order status")
    
    # Configuration
    config_group = parser.add_argument_group("Configuration")
    config_group.add_argument("--api-key", help="Binance API key")
    config_group.add_argument("--api-secret", help="Binance API secret")
    config_group.add_argument("--log-dir", default="logs", help="Log directory (default: logs)")
    
    return parser


def load_credentials(args: argparse.Namespace):
    """Load API credentials from args or environment."""
    api_key = args.api_key or os.getenv("BINANCE_API_KEY")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        print("\n❌ Error: API credentials required")
        print("\nSet environment variables:")
        print("  export BINANCE_API_KEY='your_api_key'")
        print("  export BINANCE_API_SECRET='your_api_secret'")
        print("\nOr use: --api-key KEY --api-secret SECRET")
        sys.exit(1)
    
    return api_key, api_secret


def query_balance(client: BinanceFuturesClient):
    """Query and display account balance."""
    balance = client.get_balance()
    
    print("\n" + "=" * 60)
    print("ACCOUNT BALANCE")
    print("=" * 60)
    
    # Filter non-zero balances
    non_zero = [b for b in balance if float(b.get("balance", 0)) > 0]
    
    if not non_zero:
        print("\nNo assets with non-zero balance found.")
    else:
        for asset in non_zero:
            print(f"\n{asset['asset']}:")
            print(f"  Balance:    {asset['balance']}")
            print(f"  Available:  {asset['availableBalance']}")
    
    print("\n" + "=" * 60 + "\n")


def query_open_orders(client: BinanceFuturesClient, symbol: str = None):
    """Query and display open orders."""
    orders = client.get_open_orders(symbol)
    
    print("\n" + "=" * 60)
    print("OPEN ORDERS")
    print("=" * 60)
    
    if not orders:
        print("\nNo open orders found.")
    else:
        for order in orders:
            print(f"\nOrder ID: {order['orderId']}")
            print(f"  Symbol:   {order['symbol']}")
            print(f"  Side:     {order['side']}")
            print(f"  Type:     {order['type']}")
            print(f"  Price:    {order['price']}")
            print(f"  Quantity: {order['origQty']}")
            print(f"  Status:   {order['status']}")
            print("  " + "-" * 40)
    
    print("\n" + "=" * 60 + "\n")


def query_positions(client: BinanceFuturesClient):
    """Query and display current positions."""
    positions = client.get_positions()
    
    print("\n" + "=" * 60)
    print("CURRENT POSITIONS")
    print("=" * 60)
    
    # Filter non-zero positions
    active = [p for p in positions if float(p.get("positionAmt", 0)) != 0]
    
    if not active:
        print("\nNo active positions found.")
    else:
        for pos in active:
            print(f"\n{pos['symbol']}:")
            print(f"  Position:   {pos['positionAmt']}")
            print(f"  Entry:     {pos['entryPrice']}")
            print(f"  Unrealized PnL: {pos['unRealizedProfit']}")
    
    print("\n" + "=" * 60 + "\n")


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging(log_dir=args.log_dir)
    
    # Load credentials
    api_key, api_secret = load_credentials(args)
    
    try:
        # Initialize client
        print("\n🔌 Connecting to Binance Futures Testnet...")
        client = BinanceFuturesClient(api_key, api_secret)
        order_manager = OrderManager(client)
        
        # Handle commands
        if args.balance:
            query_balance(client)
        
        elif args.open_orders:
            query_open_orders(client, args.symbol)
        
        elif args.positions:
            query_positions(client)
        
        elif args.cancel_order:
            if not args.symbol:
                print("\n❌ Error: --symbol is required for canceling orders")
                sys.exit(1)
            result = client.cancel_order(args.symbol, args.cancel_order)
            print(f"\n✅ Order {args.cancel_order} cancelled: {result['status']}\n")
        
        elif args.query_order:
            if not args.symbol:
                print("\n❌ Error: --symbol is required for querying orders")
                sys.exit(1)
            response = order_manager.get_order_status(args.symbol, args.query_order)
            print_order_summary(response)
        
        elif args.symbol and args.side and args.type and args.quantity:
            # Place order
            response = order_manager.place_order(
                symbol=args.symbol,
                side=args.side,
                order_type=args.type,
                quantity=args.quantity,
                price=args.price
            )
            print_order_summary(response)
        
        else:
            parser.print_help()
            print("\n💡 Use --help for more information")
        
        # Cleanup
        client.close()
        
    except ValidationError as e:
        print(f"\n❌ Validation Error:\n{e}\n")
        sys.exit(1)
    except BinanceAPIError as e:
        print(f"\n❌ {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}\n")
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
