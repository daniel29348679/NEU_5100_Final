from datetime import datetime
from typing import Dict, List, Optional, Tuple

from app.domain.models import Holding, PriceSample, Side, Trade


def get_holdings(conn, user_id: int) -> List[Holding]:
    cur = conn.cursor()
    cur.execute("SELECT * FROM holdings WHERE user_id = ? ORDER BY symbol", (user_id,))
    rows = cur.fetchall()
    return [
        Holding(
            user_id=row["user_id"],
            symbol=row["symbol"],
            quantity=row["quantity"],
            avg_cost=row["avg_cost"],
            updated_at=row["updated_at"],
        )
        for row in rows
    ]


def get_holding(conn, user_id: int, symbol: str) -> Optional[Holding]:
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM holdings WHERE user_id = ? AND symbol = ?",
        (user_id, symbol),
    )
    row = cur.fetchone()
    if not row:
        return None
    return Holding(
        user_id=row["user_id"],
        symbol=row["symbol"],
        quantity=row["quantity"],
        avg_cost=row["avg_cost"],
        updated_at=row["updated_at"],
    )


def upsert_holding(
    conn,
    user_id: int,
    symbol: str,
    quantity: float,
    avg_cost: float,
) -> None:
    cur = conn.cursor()
    now = datetime.utcnow()
    cur.execute(
        """
        INSERT INTO holdings (user_id, symbol, quantity, avg_cost, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id, symbol) DO UPDATE SET
            quantity = excluded.quantity,
            avg_cost = excluded.avg_cost,
            updated_at = excluded.updated_at
        """,
        (user_id, symbol, quantity, avg_cost, now),
    )
    conn.commit()


def delete_holding(conn, user_id: int, symbol: str) -> None:
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM holdings WHERE user_id = ? AND symbol = ?",
        (user_id, symbol),
    )
    conn.commit()


def create_trade(
    conn,
    user_id: int,
    symbol: str,
    side: Side,
    base_qty: float,
    price: float,
    fee: float,
    quote_total: float,
) -> Trade:
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO trades (user_id, symbol, side, base_qty, price, fee, quote_total)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, symbol, side.value, base_qty, price, fee, quote_total),
    )
    trade_id = cur.lastrowid
    conn.commit()
    return get_trade(conn, trade_id)


def get_trade(conn, trade_id: int) -> Trade:
    cur = conn.cursor()
    cur.execute("SELECT * FROM trades WHERE id = ?", (trade_id,))
    row = cur.fetchone()
    return Trade(
        id=row["id"],
        user_id=row["user_id"],
        symbol=row["symbol"],
        side=Side(row["side"]),
        base_qty=row["base_qty"],
        price=row["price"],
        fee=row["fee"],
        quote_total=row["quote_total"],
        executed_at=row["executed_at"],
    )


def list_trades(conn, user_id: int) -> List[Trade]:
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM trades WHERE user_id = ? ORDER BY executed_at DESC",
        (user_id,),
    )
    rows = cur.fetchall()
    return [
        Trade(
            id=row["id"],
            user_id=row["user_id"],
            symbol=row["symbol"],
            side=Side(row["side"]),
            base_qty=row["base_qty"],
            price=row["price"],
            fee=row["fee"],
            quote_total=row["quote_total"],
            executed_at=row["executed_at"],
        )
        for row in rows
    ]


def insert_price_sample(conn, symbol: str, ts: datetime, price: float) -> None:
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO price_samples (symbol, ts, price) VALUES (?, ?, ?)",
        (symbol, ts, price),
    )
    conn.commit()


def get_price_samples_24h(conn, symbol: str) -> List[PriceSample]:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT * FROM price_samples
        WHERE symbol = ? AND ts >= datetime('now', '-1 day')
        ORDER BY ts
        """,
        (symbol,),
    )
    rows = cur.fetchall()
    return [
        PriceSample(
            id=row["id"],
            symbol=row["symbol"],
            ts=row["ts"],
            price=row["price"],
        )
        for row in rows
    ]

