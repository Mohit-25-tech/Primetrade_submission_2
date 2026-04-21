# Binance Futures Testnet Trading Bot

This project is a Python CLI application for placing orders on the Binance Futures Testnet (USDT-M). It supports `MARKET` and `LIMIT` orders as required by the assignment, plus a bonus `STOP_MARKET` order type.

## Features

- Place `MARKET`, `LIMIT`, and `STOP_MARKET` orders on Binance Futures Testnet
- Support both `BUY` and `SELL`
- Validate CLI input before calling the Binance API
- Keep API, order, validation, and CLI responsibilities separated
- Log requests, responses, and errors to a file in `logs/trading_bot.log`
- Include clean sample success logs for one MARKET order and one LIMIT order
- Handle validation failures, Binance API errors, and network failures cleanly

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  cli.py
requirements.txt
README.md
```

## Requirements

- Python 3.10+
- Binance Futures Testnet account
- Binance Futures Testnet API key and secret

## Setup

1. Create and activate a virtual environment.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies.

```powershell
pip install -r requirements.txt
```

Optional for local tests:

```powershell
pip install -r requirements-dev.txt
```

3. Set your Binance Futures Testnet credentials.

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

You can also create a local `.env` file from `.env.example`. The CLI now loads `.env` automatically if it exists.

```dotenv
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

## How To Run

All commands below must be run from the repository root.

### MARKET order

```powershell
python trading_bot/cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001 --ping
```

Equivalent module-style command:

```powershell
python -m trading_bot.cli --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001 --ping
```

### LIMIT order

```powershell
python trading_bot/cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 90000 --ping
```

### Bonus: STOP_MARKET order

```powershell
python trading_bot/cli.py --symbol BTCUSDT --side SELL --order-type STOP_MARKET --quantity 0.001 --stop-price 85000 --ping
```

### Passing credentials directly

```powershell
python trading_bot/cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001 --api-key your_key --api-secret your_secret
```

## Output

The CLI prints:

- order request summary
- order response details such as `orderId`, `status`, `executedQty`, and `avgPrice` when present
- a final success or failure message

All API requests, responses, and errors are also logged to:

`logs/trading_bot.log`

Submission-ready sample logs are included here:

- `logs/market_order.log`
- `logs/limit_order.log`

## Local Test Commands

```powershell
python trading_bot/cli.py --help
pytest
```

## Assumptions

- The bot targets Binance USDT-M Futures Testnet at `https://testnet.binancefuture.com`
- Users provide a valid testnet account, API credentials, and sufficient testnet balance
- The CLI does not currently fetch exchange filters, so quantity and price precision must match what Binance accepts for the selected symbol
- This submission focuses on order placement rather than position management or order querying

## Notes For Submission

- Run one successful `MARKET` order and one successful `LIMIT` order with your own testnet credentials before submitting
- Include `logs/market_order.log` and `logs/limit_order.log` in the repo as the clean submission log files
- If Binance rejects an order because of symbol precision or margin limits, the exact error will be logged and printed so you can adjust the inputs quickly

## Suggested GitHub Submission Checklist

- Push the full repository with source code, `README.md`, `requirements.txt`, and your final log file(s)
- Add your successful `MARKET` and `LIMIT` execution logs before sharing the repo
- Verify the commands in this README run as written from a clean clone
