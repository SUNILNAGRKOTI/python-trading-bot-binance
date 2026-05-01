# Binance Futures Trading Bot

A simple Python trading bot for Binance Futures Testnet (USDT-M) with CLI interface, input validation, and logging.

## Setup

### Prerequisites

- Python 3.8+
- Binance Futures Testnet account with API credentials

### 1. Get API Credentials

1. Visit https://testnet.binancefuture.com/
2. Register and generate API credentials
3. Fund your testnet account with USDT

### 2. Install Dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 3. Set Environment Variables

```bash
# Linux/macOS
export BINANCE_API_KEY="your_api_key"
export BINANCE_API_SECRET="your_api_secret"

# Windows PowerShell
$env:BINANCE_API_KEY="your_api_key"
$env:BINANCE_API_SECRET="your_api_secret"
```

## Usage

### Place Orders

```bash
# Market order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Limit order
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
```

### Query Account

```bash
# Check balance
python cli.py --balance

# View open orders
python cli.py --open-orders

# View positions
python cli.py --positions
```

### Manage Orders

```bash
# Query order status
python cli.py --query-order 123456 --symbol BTCUSDT

# Cancel order
python cli.py --cancel-order 123456 --symbol BTCUSDT
```

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py         # Binance API client
│   ├── orders.py         # Order placement logic
│   ├── validators.py     # Input validation
│   └── logging_config.py # Logging setup
├── cli.py                # CLI entry point
├── README.md
├── requirements.txt
└── logs/                 # Log files (auto-created)
```

## Features

- **Order Types**: MARKET and LIMIT
- **Order Sides**: BUY and SELL
- **CLI Interface**: argparse-based command-line interface
- **Input Validation**: Symbol, side, type, quantity, and price validation
- **Logging**: All API requests, responses, and errors logged to file
- **Error Handling**: Comprehensive exception handling

## Assumptions

1. Uses Binance Futures Testnet (not mainnet)
2. Only USDT-margined futures pairs supported
3. Users must provide correct quantity/price precision for each symbol
4. Default leverage is used (can be changed via Binance UI)

## Log Files

Logs are written to the `logs/` directory with timestamps:
- API requests and responses
- Order placements
- Errors and exceptions

Log format:
```
2024-01-15 14:30:25 | INFO     | API Request: POST /fapi/v1/order
2024-01-15 14:30:25 | INFO     | API Response: 200
```
