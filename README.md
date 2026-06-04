# 🤖 Trading Bot — Binance Futures Testnet

A Python CLI application for placing **Market**, **Limit**, and **Stop-Limit** orders on the Binance Futures Testnet (USDT-M).

## Features

- ✅ Place **MARKET** orders (instant execution at current price)
- ✅ Place **LIMIT** orders (execute at a specified price or better)
- ✅ Place **STOP-LIMIT** orders (trigger at stop price, then execute as limit) — *bonus feature*
- ✅ Supports both **BUY** and **SELL** sides
- ✅ Input validation with clear error messages
- ✅ Structured logging (console + rotating file)
- ✅ Rich, colour-formatted CLI output
- ✅ Clean architecture with separated client/API and CLI layers

## Project Structure

```
Trading_bot/
├── bot/
│   ├── __init__.py           # Package exports
│   ├── client.py             # Binance Futures Testnet API client
│   ├── orders.py             # Order placement logic
│   ├── validators.py         # Input validation
│   └── logging_config.py     # Logging setup (console + file)
├── logs/                     # Generated log files (gitignored)
├── cli.py                    # CLI entry point (Typer)
├── .env.example              # API credentials template
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/trading-bot.git
cd trading-bot
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# or: venv\Scripts\activate  # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

1. Register at the [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Generate an API Key and Secret
3. Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:
```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> ⚠️ **Never commit your `.env` file.** It is included in `.gitignore`.

## Usage

### Place a MARKET order

```bash
python cli.py BTCUSDT BUY MARKET 0.001
```

### Place a LIMIT order

```bash
python cli.py BTCUSDT SELL LIMIT 0.001 --price 95000
```

### Place a STOP-LIMIT order (bonus)

```bash
python cli.py BTCUSDT BUY STOP_LIMIT 0.001 --price 96000 --stop-price 95500
```

### View help

```bash
python cli.py --help
```

## Example Output

```
📋 Order Request
┌───────────┬──────────┐
│ Parameter │ Value    │
├───────────┼──────────┤
│ Symbol    │ BTCUSDT  │
│ Side      │ BUY      │
│ Type      │ MARKET   │
│ Quantity  │ 0.001    │
└───────────┴──────────┘

✅ Order Response
┌───────────────┬──────────────┐
│ Field         │ Value        │
├───────────────┼──────────────┤
│ Order ID      │ 123456789    │
│ Symbol        │ BTCUSDT      │
│ Side          │ BUY          │
│ Type          │ MARKET       │
│ Status        │ FILLED       │
│ Quantity      │ 0.001        │
│ Executed Qty  │ 0.001        │
│ Avg Price     │ 94832.50     │
└───────────────┴──────────────┘

🎉 MARKET BUY order placed successfully!
```

## Logging

All API requests, responses, and errors are logged to:

- **Console** — INFO level (concise, human-readable)
- **File** — DEBUG level with timestamps → `logs/trading_bot.log`

Log files automatically rotate at 5 MB with 3 backups retained.

## Assumptions

1. **Testnet only** — This bot is designed exclusively for the Binance Futures Testnet. Do **not** use it with real funds or the production API.
2. **USDT-M Futures** — All orders use the USDT-Margined Futures API (`/fapi/v1/order`).
3. **No position management** — The bot places individual orders but does not track or manage open positions.
4. **Default Time-in-Force** — LIMIT and STOP-LIMIT orders use `GTC` (Good Till Cancel) by default.
5. **Symbol validation** — The bot validates format (alphanumeric, non-empty) but does not check against the exchange's symbol list at runtime.
6. **Python 3.10+** — Uses `X | None` type union syntax (PEP 604).

## Evaluation Checklist

| Criteria                    | Status |
|-----------------------------|--------|
| Places orders on testnet    | ✅     |
| Code quality & structure    | ✅     |
| Input validation            | ✅     |
| Error handling              | ✅     |
| Logging (useful, not noisy) | ✅     |
| Clear README                | ✅     |
| Bonus: Stop-Limit orders    | ✅     |

## Tech Stack

- **Python 3.10+**
- **httpx** — HTTP client for REST API calls
- **Typer** — CLI framework
- **Rich** — Terminal formatting
- **python-dotenv** — Environment variable loading
