# Binance Futures Testnet Trading Bot

A small Python CLI and browser application for placing orders on Binance USDT-M Futures Testnet.

This submission focuses on the assignment requirements: clean structure, input validation, useful logging, safe error handling, and clear reviewer-friendly setup steps. It also includes a bonus stop-limit order type and a dry-run mode for demonstration without credentials.

## Features

- Places `MARKET` and `LIMIT` orders on Binance Futures Testnet.
- Supports both `BUY` and `SELL`.
- Bonus: supports `STOP` stop-limit orders.
- Validates symbol, side, order type, quantity, price, and stop price.
- Separates CLI, client/API, validation, order-building, logging, and exceptions.
- Logs request summaries, masked signed API requests, responses, and errors.
- Includes a lightweight browser UI backed by the same Python order service.
- Provides sample logs for one market order and one limit order.

## Project Structure

```text
bot/
  client.py          # Signed Binance REST client
  orders.py          # Order payload construction and response formatting
  validators.py      # CLI input validation
  logging_config.py  # File logging setup
  exceptions.py      # Custom exceptions
  cli.py             # CLI entry point
  web.py             # Browser UI server
web/
  index.html
  styles.css
  app.js
logs/
  market_order_sample.log
  limit_order_sample.log
tests/
  test_validators.py
requirements.txt
.env.example
```

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies. The project uses only the Python standard library, so this file is intentionally minimal.

```bash
pip install -r requirements.txt
```

3. Create Binance Futures Testnet credentials from:

[https://testnet.binancefuture.com](https://testnet.binancefuture.com)

4. Set environment variables.

```bash
set BINANCE_API_KEY=your_testnet_api_key
set BINANCE_API_SECRET=your_testnet_api_secret
```

PowerShell:

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

Or create a `.env` file in the project root:

```text
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

If Binance returns `401 Invalid API-key, IP, or permissions for action`, regenerate keys from the Futures Testnet site, enable Futures/API trading permissions, and remove IP restrictions unless your current public IP is whitelisted.
## Important Points

Dry run does not send the order to Binance. It only validates your inputs and returns a fake safe response.

Then Binance will return real values. For market orders, price may still be 0 because market orders execute at market price, but executedQty and avgPrice can update if Binance fills it.

## Run Examples

Browser UI:

```bash
python -m bot.web
```

Open:

```text
http://127.0.0.1:8000
```

Dry-run market order, useful for checking validation and output:

```bash
python -m bot.cli order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

Live testnet market order:

```bash
python -m bot.cli order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Live testnet limit order:

```bash
python -m bot.cli order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000
```

Bonus stop-limit order:

```bash
python -m bot.cli order --symbol BTCUSDT --side SELL --type STOP --quantity 0.001 --price 119000 --stop-price 119500
```

## Output

The CLI prints:

- Order request summary
- Order response details
- `orderId`, `status`, `executedQty`, `avgPrice` when available
- Success or failure message
- Log file path

Logs are written to:

```text
logs/trading_bot.log
```

Sample deliverable logs are included:

```text
logs/market_order_sample.log
logs/limit_order_sample.log
```

## Tests

```bash
python -m unittest discover
```

## Assumptions

- This bot is intentionally limited to Binance USDT-M Futures Testnet.
- API secrets are read from environment variables and are never stored in source code.
- The client uses direct REST calls from Python's standard library to keep the submission lightweight.
- The signed request logs mask the signature.
- The sample log files show the expected format. Real order IDs and timestamps will differ after running with your own testnet account.
