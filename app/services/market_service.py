import logging
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, Optional

from app.providers.quotes import (
    BaseQuoteProvider,
    LiveQuoteProvider,
    MockQuoteProvider,
    SUPPORTED_SYMBOLS,
)
from app.repo.db import get_connection, init_db
from app.repo.trading_repo import insert_price_sample

logger = logging.getLogger(__name__)


@dataclass
class Quote:
    symbol: str
    price: float
    source: str


class MarketDataService:
    def __init__(self) -> None:
        self.live_provider = LiveQuoteProvider()
        self.mock_provider = MockQuoteProvider()
        self.use_mock = False
        self._cache: Dict[str, Quote] = {}
        self._last_update: Optional[datetime] = None
        self._last_live_fail: Optional[datetime] = None
        # minimum time between external quote fetches
        self.min_refresh_seconds = 5
        # cooldown after a live failure (e.g., HTTP 429)
        self.live_cooldown_seconds = 60

    def get_quotes(self) -> Dict[str, Quote]:
        now = datetime.utcnow()

        # Serve cached quotes if still fresh
        if (
            self._cache
            and self._last_update
            and (now - self._last_update).total_seconds() < self.min_refresh_seconds
        ):
            return self._cache

        provider: BaseQuoteProvider
        provider_name: str

        # If we recently failed live, stay on mock for a cooldown window
        if (
            self._last_live_fail
            and (now - self._last_live_fail).total_seconds() < self.live_cooldown_seconds
        ):
            provider = self.mock_provider
            provider_name = "mock"
            self.use_mock = True
        elif self.use_mock:
            provider = self.mock_provider
            provider_name = "mock"
        else:
            provider = self.live_provider
            provider_name = "live"

        try:
            prices = provider.get_quotes(SUPPORTED_SYMBOLS)
            if provider_name == "live":
                self.use_mock = False
                self._last_live_fail = None
            else:
                self.use_mock = True

            quotes = {
                sym: Quote(symbol=sym, price=price, source=provider_name)
                for sym, price in prices.items()
            }
            self._cache = quotes
            self._last_update = now
            return quotes
        except Exception as exc:  # noqa: BLE001
            logger.error("Error fetching %s quotes: %s; falling back to mock", provider_name, exc)
            # Remember failure time and switch to mock
            self.use_mock = True
            self._last_live_fail = now
            prices = self.mock_provider.get_quotes(SUPPORTED_SYMBOLS)
            quotes = {
                sym: Quote(symbol=sym, price=price, source="mock")
                for sym, price in prices.items()
            }
            self._cache = quotes
            self._last_update = now
            return quotes

    def start_background_sampling(self, interval_seconds: int = 60) -> None:
        def loop() -> None:
            conn = get_connection()
            init_db(conn)
            try:
                while True:
                    now = datetime.utcnow()
                    quotes = self.get_quotes()
                    for sym, quote in quotes.items():
                        insert_price_sample(conn, sym, now, quote.price)
                    time.sleep(interval_seconds)
            finally:
                conn.close()

        thread = threading.Thread(target=loop, daemon=True)
        thread.start()
