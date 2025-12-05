# Requirements Specification

## Problem Statement

Learners need a safe way to practice crypto trading without risking real money. This project provides a simple web-based paper trading platform where users can trade a small set of crypto assets using virtual funds, track their portfolio, and review performance.

## Target Users

- Students learning software engineering and web development
- Beginners learning basic trading concepts
- Demo users in a classroom or interview setting

## Assumptions and Constraints

- Only three symbols are supported: BTC, ETH, SOL.
- Only market orders are implemented; they execute at the current quote price.
- No real funds or real orders are ever used.
- Single-region deployment with one FastAPI application and one SQLite database file.
- Backend written entirely in Python 3.11+.
- Minimal tech stack: FastAPI, Jinja2, HTMX, SQLite, bcrypt.

## Functional Requirements

- Users can register with email and password.
- Passwords are stored using bcrypt hashing.
- Users can log in and log out; session managed via secure cookies.
- A new user is initialized with 10,000 USDT virtual cash (configurable).
- Users can view a markets dashboard showing BTC/ETH/SOL prices.
- Users can open a symbol detail page showing current price and a simple 24h price chart.
- Users can place market buy orders in quote currency (USDT).
- Users can place market sell orders in base currency (BTC/ETH/SOL).
- Trades execute immediately at the current quote with a configurable fee (default 0.1%).
- Invalid trades (negative amount, insufficient cash/holdings) are rejected with clear error messages.
- Portfolio page shows cash, holdings, account value, and unrealized PnL.
- Trade history page lists executed trades with timestamps, prices, and fees.
- Users can reset their paper account to the initial cash balance (clears holdings and trades).
 - Fees are charged in quote currency (USDT), reduce cash balance, are stored per-trade, and are not included in the average cost basis or PnL calculations.

## Non-Functional Requirements

- Security
  - Passwords are hashed with bcrypt.
  - Authenticated routes require a valid session cookie.
  - Basic server-side validation on trade inputs.
- Reliability
  - If the live quote API fails, the system falls back to a mock quote provider.
  - A banner is shown when mock quotes are in use.
- Maintainability
  - Clear separation between routes, services, domain models, and repository layer.
  - Single monolith application for easier deployment.
- Performance
  - Quotes are fetched on demand and sampled every minute for charts.
  - Minimal external dependencies and simple synchronous IO.
- Testability
  - Core trading and PnL logic is unit tested.

## Out of Scope

- Limit orders, order book, margin, leverage, or liquidation logic.
- Support for more than three symbols.
- Historical backtesting or importing external trades.
- Real-money deposits, withdrawals, or integration with real exchanges.
- Advanced analytics, charting libraries, or technical indicators.

## Acceptance Criteria Checklist

- [ ] User can register, log in, and log out.
- [ ] New user starts with 10,000 USDT (or configured amount).
- [ ] Markets dashboard shows live (or mock) prices for BTC/ETH/SOL.
- [ ] Symbol detail page shows current price and 24h chart (when enough samples exist).
- [ ] User can place market buy and sell orders with clear validation errors.
- [ ] Portfolio page shows cash, holdings, and unrealized PnL.
- [ ] Trade history page lists all trades for the user.
- [ ] Reset account clears holdings and trades and resets cash to initial balance.
- [ ] Live quote provider failure automatically falls back to mock provider with UI notice.
- [ ] Application runs locally and via Docker using documented commands.
- [ ] Unit tests for trade validation and PnL logic pass.
