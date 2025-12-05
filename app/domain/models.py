from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass
class User:
    id: int
    email: str
    password_hash: bytes
    created_at: datetime


@dataclass
class Account:
    user_id: int
    cash_balance: float
    updated_at: datetime


@dataclass
class Holding:
    user_id: int
    symbol: str
    quantity: float
    avg_cost: float
    updated_at: datetime


@dataclass
class Trade:
    id: int
    user_id: int
    symbol: str
    side: Side
    base_qty: float
    price: float
    fee: float
    quote_total: float
    executed_at: datetime


@dataclass
class PriceSample:
    id: int
    symbol: str
    ts: datetime
    price: float


@dataclass
class PnL:
    realized: float
    unrealized: float
    total: float


@dataclass
class ValidationError:
    field: str
    message: str


@dataclass
class TradeResult:
    trade: Trade
    pnl: PnL
    message: str

