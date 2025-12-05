# Crypto Paper Trading Platform

Minimal, production-quality crypto paper trading web platform built with FastAPI, Jinja2, HTMX, and SQLite for NEU 5100 final project.

## Features

- User registration and login with hashed passwords
- Session-based auth using secure cookies
- Virtual trading account with initial cash balance
- Market buy/sell at live quote price (BTC, ETH, SOL)
- Portfolio view with holdings and unrealized PnL
- Trade history with fees and timestamps
- Live quote provider with fallback mock provider
- SQLite persistence with automatic schema initialization

## Quick Start (Local)

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000` in your browser.

## Quick Start (Docker)

```bash
docker build -t crypto-paper-trading .
docker run --env-file .env -p 8000:8000 crypto-paper-trading
```

See `docs/deployment.md` for detailed deployment instructions.
