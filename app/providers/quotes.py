import json
import logging
import random
import time
from typing import Dict, List
from urllib import error, parse, request

from app.config import settings

logger = logging.getLogger(__name__)


SUPPORTED_SYMBOLS = ["BTC", "ETH", "SOL"]
SYMBOL_ID_MAP = {"BTC": "bitcoin", "ETH": "ethereum", "SOL": "solana"}


class BaseQuoteProvider:
    def get_quotes(self, symbols: List[str]) -> Dict[str, float]:
        raise NotImplementedError


class LiveQuoteProvider(BaseQuoteProvider):
    def get_quotes(self, symbols: List[str]) -> Dict[str, float]:
        ids = ",".join(SYMBOL_ID_MAP[s] for s in symbols)
        params = parse.urlencode({"ids": ids, "vs_currencies": "usd"})
        url = f"{settings.quote_api_url}?{params}"
        backoff = 1.0
        for attempt in range(3):
            try:
                with request.urlopen(url, timeout=5) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                prices: Dict[str, float] = {}
                for sym in symbols:
                    coingecko_id = SYMBOL_ID_MAP[sym]
                    prices[sym] = float(data[coingecko_id]["usd"])
                return prices
            except error.HTTPError as exc:
                # 429 and similar should trigger fast fallback and cooldown
                logger.warning(
                    "Live quote provider HTTP error (attempt %s): %s",
                    attempt + 1,
                    exc,
                )
                if exc.code == 429:
                    break
                time.sleep(backoff)
                backoff *= 2
            except Exception as exc:  # noqa: BLE001
                logger.warning("Live quote provider error (attempt %s): %s", attempt + 1, exc)
                time.sleep(backoff)
                backoff *= 2
        raise RuntimeError("Live quote provider failed")


class MockQuoteProvider(BaseQuoteProvider):
    def __init__(self) -> None:
        self._prices: Dict[str, float] = {
            "BTC": 50000.0,
            "ETH": 2500.0,
            "SOL": 100.0,
        }

    def get_quotes(self, symbols: List[str]) -> Dict[str, float]:
        for sym in symbols:
            base = self._prices.get(sym, 100.0)
            change = random.uniform(-0.01, 0.01)
            new_price = max(1.0, base * (1.0 + change))
            self._prices[sym] = new_price
        return {sym: self._prices[sym] for sym in symbols}
