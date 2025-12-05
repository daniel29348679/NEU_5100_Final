import os
from dataclasses import dataclass


@dataclass
class Settings:
    secret_key: str
    initial_cash: float
    trading_fee_bps: float
    quote_api_url: str
    db_path: str
    environment: str


def get_settings() -> Settings:
    secret_key = os.getenv("SECRET_KEY", "dev_secret_change_me")
    initial_cash = float(os.getenv("INITIAL_CASH", "10000"))
    trading_fee_bps = float(os.getenv("TRADING_FEE_BPS", "10"))
    quote_api_url = os.getenv(
        "QUOTE_API_URL",
        "https://api.coingecko.com/api/v3/simple/price",
    )
    db_path = os.getenv("DB_PATH", "./data/app.db")
    environment = os.getenv("ENVIRONMENT", "development")

    return Settings(
        secret_key=secret_key,
        initial_cash=initial_cash,
        trading_fee_bps=trading_fee_bps,
        quote_api_url=quote_api_url,
        db_path=db_path,
        environment=environment,
    )


settings = get_settings()

