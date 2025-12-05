# Presentation Outline (10–12 Minutes)

## 1. Introduction (1–2 minutes)

- Problem: Beginners need a safe environment to practice crypto trading.
- Goal: A minimal, production-quality paper trading platform with virtual funds.
- Constraints: One language (Python), one DB (SQLite), minimal tooling.

## 2. Demo (5–6 minutes)

1. **Landing Page**
   - Show disclaimer and CTA to register/log in.
2. **Register & Login**
   - Register a new user; highlight initial 10,000 USDT balance.
3. **Markets Dashboard**
   - Show BTC/ETH/SOL with live prices.
   - Point out mock prices banner if live API is down.
4. **Symbol Detail & Trading**
   - Open BTC detail page.
   - Place a small market buy using USDT amount.
   - Place a market sell using BTC quantity.
   - Highlight inline validations for invalid trades.
5. **Portfolio View**
   - Show updated cash, holdings, and unrealized PnL.
   - Mention that price samples build a simple 24h chart.
6. **Trade History & Reset**
   - Show trade history table.
   - Reset account and verify portfolio resets.

## 3. Architecture (2–3 minutes)

- Walk through the Mermaid diagram in `docs/architecture.md`.
- Emphasize:
  - Monolith FastAPI app with clear boundaries.
  - Domain and service layers encapsulate business logic.
  - SQLite as the single source of truth.
  - Live + mock quote providers with fallback and banner.
- Mention trade rules:
  - Market orders only, fees in basis points.
  - Average-cost basis for holdings.
  - Realized vs unrealized PnL computation.

## 4. Implementation Highlights (1–2 minutes)

- Show `trade_service.py` for validation, execution, and PnL logic.
- Show `market_service.py` for quote provider abstraction and sampling thread.
- Show `portfolio_service.py` summarizing holdings and PnL.
- Briefly mention tests for trade validation and PnL.

## 5. Lessons Learned & Future Work (1–2 minutes)

- Lessons:
  - Value of keeping architecture simple and cohesive.
  - Importance of separating concerns (routes vs services vs repo).
  - Handling external dependencies (quote API) gracefully.
- Future work:
  - More symbols and basic filters on trade history.
  - Better charts using a lightweight JS chart library.
  - User-configurable fee/slippage, per-symbol PnL breakdown.

