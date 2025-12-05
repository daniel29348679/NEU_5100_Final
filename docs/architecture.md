# Architecture

## Overview

The system is a single FastAPI monolith with Jinja2 templates and a SQLite database. It follows a simple layered design:

- Routes (HTTP endpoints and page controllers)
- Services (business logic and orchestration)
- Domain models (core entities and value objects)
- Repositories (SQLite access)
- Providers (live + mock quote providers via the MarketDataService)

## Architecture Diagram

```mermaid
flowchart LR
    Browser[Browser\n(Jinja2 + HTMX)] -->|HTTP| Routes[FastAPI Routes\n(auth, markets, trade, portfolio)]
    Routes --> Services[Services\n(AuthService, TradeService,\nPortfolioService, MarketDataService)]
    Services --> Repo[Repository Layer\n(SQLite via sqlite3)]
    Services --> Quotes[Quote Providers\n(LiveQuoteProvider,\nMockQuoteProvider)]
    Repo --> DB[(SQLite DB)]
```

## Modules

- `app/main.py`
  - FastAPI app initialization
  - Session middleware
  - Startup hook to start background price sampling
  - Landing page route
- `app/routes/`
  - `auth.py`: register, login, logout
  - `markets.py`: markets dashboard
  - `trade.py`: symbol detail, buy/sell actions, trade history
  - `portfolio.py`: portfolio view and reset
  - `deps.py`: common dependencies like `get_current_user`
- `app/services/`
  - `auth_service.py`: registration and authentication
  - `trade_service.py`: trade validation, execution, cost basis, fees, PnL
  - `portfolio_service.py`: aggregates positions and unrealized PnL
  - `market_service.py`: manages quote providers and background sampling
- `app/domain/models.py`
  - Defines User, Account, Holding, Trade, PriceSample, PnL, enums, and validation structures.
- `app/repo/`
  - `db.py`: SQLite connection and schema initialization
  - `schema.sql`: DB schema definition
  - `user_repo.py`: user and account operations
  - `trading_repo.py`: holdings, trades, and price samples

## Rationale

- **Monolith**: A single FastAPI app and a single SQLite database minimize operational complexity and are ideal for a classroom demo.
- **SQLite**: Lightweight, file-based, no external dependencies, and sufficient for a paper trading simulator.
- **Plain sqlite3**: Avoids complexity of ORM + migrations; schema is defined once and auto-created on startup.
- **Jinja2 + HTMX**: Server-rendered HTML is simple and robust. HTMX allows incremental enhancement but is used lightly to keep the frontend minimal.
- **Service Layer**: Trade logic (fees, validation, cost basis, PnL) is isolated from web and DB layers, making it easier to test.
- **Quote Providers**: Explicit separation of live and mock providers allows graceful fallback and deterministic behavior when the external API is unavailable.

