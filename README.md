# 🤖 Binance Futures Testnet Trading Bot

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Binance](https://img.shields.io/badge/Binance-Futures_Testnet-yellow?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

A clean, production-structured Python CLI trading bot for **Binance USDT-M Futures Testnet**.
Supports MARKET, LIMIT, and STOP_MARKET orders with structured logging, full input validation,
and proper error handling.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (signing, requests, errors)
│   ├── orders.py          # Order placement logic (MARKET, LIMIT, STOP_MARKET)
│   ├── validators.py      # Input validation with clear error messages
│   └── logging_config.py  # Dual logging: file (DEBUG) + console (INFO)
├── logs/
│   ├── market_order_sample.log
│   └── limit_order_sample.log
├── cli.py                 # CLI entry point (argparse)
├── .env.example           # Environment variable template
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with GitHub
3. Click **"API Key"** at the top right
4. Copy your API Key and Secret

### 2. Clone and Install

```bash
git clone https://github.com/CharonK652302/binance-futures-bot
cd binance-futures-bot

python -m venv venv
venv\Scripts\activate     # Windows
source venv/bin/activate  # Mac/Linux

pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env and paste your testnet API key and secret
```

Your `.env` file:
```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## 🚀 How to Run

### Place a MARKET Order

```bash
# BUY 0.001 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# SELL 0.01 ETH at market price
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Place a LIMIT Order

```bash
# BUY 0.001 BTC if price drops to $90,000
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 90000

# SELL 0.01 ETH at $2,500
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2500
```

### Place a STOP_MARKET Order (Bonus)

```bash
# Stop-loss: SELL if BTC drops to $85,000
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --price 85000
```

### Utility Commands

```bash
# Test connectivity
python cli.py --ping

# Check USDT balance
python cli.py --balance

# Get current BTC price
python cli.py --symbol BTCUSDT --price-check

# List open orders
python cli.py --open-orders
python cli.py --open-orders --symbol BTCUSDT

# Show help
python cli.py --help
```

---

## 📊 Sample Output

### MARKET Order
```
╔══════════════════════════════════════════════════════╗
║     Binance Futures Testnet — Trading Bot v1.0       ║
╚══════════════════════════════════════════════════════╝

=======================================================
  ORDER REQUEST SUMMARY
=======================================================
  Type         : MARKET
  Symbol       : BTCUSDT
  Side         : BUY
  Quantity     : 0.001
  Price        : Market (best available)
=======================================================

=======================================================
  ORDER PLACED SUCCESSFULLY
=======================================================
  Order ID     : 4751829304
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : FILLED
  Quantity     : 0.001
  Executed Qty : 0.001
  Avg Price    : $95,234.50
=======================================================

  ✅ Market order placed successfully!
```

### LIMIT Order
```
=======================================================
  ORDER REQUEST SUMMARY
=======================================================
  Type         : LIMIT
  Symbol       : ETHUSDT
  Side         : SELL
  Quantity     : 0.01
  Limit Price  : $2,500.00
  TimeInForce  : GTC
=======================================================
  Status       : NEW   ← waiting to fill at target price
```

---

## 📋 All CLI Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--symbol` | str | Yes (order) | Trading pair e.g. BTCUSDT |
| `--side` | BUY/SELL | Yes (order) | Order direction |
| `--type` | MARKET/LIMIT/STOP_MARKET | Yes (order) | Order type |
| `--quantity` | float | Yes (order) | Amount to trade |
| `--price` | float | LIMIT/STOP | Limit or stop price |
| `--tif` | GTC/IOC/FOK | No | Time-in-force (default: GTC) |
| `--balance` | flag | No | Show USDT balance |
| `--open-orders` | flag | No | List open orders |
| `--price-check` | flag | No | Get current mark price |
| `--ping` | flag | No | Test connectivity |

---

## 🛡️ Error Handling

| Error Type | Handling |
|-----------|---------|
| Missing API keys | Clear message + exit with code 1 |
| Invalid symbol/side/type | ValidationError with fix hint |
| Missing price for LIMIT | ValidationError with explanation |
| Binance API error | Code + message printed + logged |
| Network failure | User-friendly message + logged |
| Timeout | Timeout message after 10s |

---

## 📝 Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log`:

- **File (DEBUG):** Full API requests, responses, signatures, timestamps
- **Console (INFO):** Clean human-readable order summaries

```
2025-05-09 14:23:01 | INFO     | Placing MARKET BUY order | BTCUSDT | Qty: 0.001
2025-05-09 14:23:01 | DEBUG    | API REQUEST | POST /fapi/v1/order | params: {...}
2025-05-09 14:23:02 | DEBUG    | API RESPONSE | status: 200 | body: {"orderId":...}
2025-05-09 14:23:02 | INFO     | MARKET order placed successfully | OrderID: 4751829304
```

---

## 🎁 Bonus Features Implemented

- ✅ **STOP_MARKET order** — third order type (stop-loss trigger)
- ✅ **Price check** — real-time mark price via `--price-check`
- ✅ **Open orders listing** — via `--open-orders`
- ✅ **Balance check** — USDT available balance via `--balance`
- ✅ **Time-in-force** — GTC/IOC/FOK support for LIMIT orders

---

## 🔧 Assumptions

1. **USDT-M Futures only** — Bot targets perpetual futures, not spot or COIN-M
2. **Testnet only** — Base URL hardcoded to `https://testnet.binancefuture.com` for safety
3. **No leverage setting** — Uses account's existing leverage (set manually on testnet)
4. **Quantity in base asset** — e.g., 0.001 = 0.001 BTC (not USDT value)
5. **No position management** — Focuses on order placement; position tracking not included

---

## 🔗 Related Projects

- [Cortex AI](https://github.com/CharonK652302/Cortex-ai) — Production RAG app
- [SQL Analytics Agent](https://github.com/CharonK652302/sql-analytics-agent) — Text-to-SQL agent
- [Grid07 AI Assignment](https://github.com/CharonK652302/Grid07-AI) — LangGraph cognitive routing

---

Built by **Sai Charan Goud Kowlampet** | [GitHub](https://github.com/CharonK652302) | [LinkedIn](https://linkedin.com/in/sai-charan-goud-kowlampet-007654284)
