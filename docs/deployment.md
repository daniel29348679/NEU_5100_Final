# Deployment and Operations

## Environment Variables

- `SECRET_KEY`: secret for signing session cookies (required).
- `INITIAL_CASH`: starting cash balance for new users (default `10000`).
- `TRADING_FEE_BPS`: fee in basis points (default `10` = 0.1%).
- `QUOTE_API_URL`: live quote API base URL (default CoinGecko simple price endpoint).
- `DB_PATH`: path to SQLite database file (default `./data/app.db`).
- `ENVIRONMENT`: `development` or `production` (affects some defaults).

An example configuration is provided in `.env.example`.

## Local Development Setup

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

The app will be available at `http://127.0.0.1:8000`.

### Database Initialization

No manual steps are required. On first request, the application:

- Connects to the SQLite database file at `DB_PATH`.
- Executes `app/repo/schema.sql` to create tables if they do not exist.

### Seed Demo User (Optional)

To simplify demos, you can register a user manually in the UI or run a one-off script that uses `AuthService` to create a user. For the scope of this project, manual registration through `/register` is sufficient.

## Docker Deployment

### Build Image

```bash
docker build -t crypto-paper-trading .
```

### Run Container

```bash
docker run --env-file .env -p 8000:8000 crypto-paper-trading
```

The container:

- Installs Python dependencies using `pyproject.toml`.
- Creates `/app/data` for the SQLite DB.
- Uses `DB_PATH=/app/data/app.db` by default.
- Serves the app with Uvicorn at port 8000.

### Data Persistence

To persist the database across container restarts, mount a volume:

```bash
docker run --env-file .env -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  crypto-paper-trading
```

## Operations Notes

- Logs are written to stdout and should be captured by the container runtime or process manager.
- The background price sampler runs in a daemon thread and writes a price sample every minute for each symbol.
- If the live quote API is unavailable, the app logs an error and falls back to a mock provider. The UI displays a banner when mock quotes are in use.
