import sqlite3

from app.services.trade_service import TradeService
from app.repo.db import init_db
from app.repo.trading_repo import get_holding
from app.repo.user_repo import get_account


def make_in_memory_conn():
    conn = sqlite3.connect(":memory:", detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    init_db(conn)
    # seed a user and account
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (email, password_hash) VALUES (?, ?)",
        ("test@example.com", b"dummy"),
    )
    user_id = cur.lastrowid
    cur.execute(
        "INSERT INTO accounts (user_id, cash_balance) VALUES (?, ?)",
        (user_id, 10000.0),
    )
    conn.commit()
    return conn, user_id


def test_validate_market_buy_insufficient_cash():
    svc = TradeService()
    result = svc.validate_market_buy(quote_amount=20000, price=100, cash_balance=1000)
    assert not result.valid
    assert any(e.field == "quote_amount" for e in result.errors)


def test_validate_market_sell_insufficient_holdings():
    svc = TradeService()
    result = svc.validate_market_sell(base_qty=2.0, holding_qty=1.0)
    assert not result.valid
    assert any(e.field == "base_qty" for e in result.errors)


def test_fee_calculation_consistency():
    svc = TradeService()
    quote_amount = 1000.0
    fee = svc._fee_from_quote(quote_amount)
    expected_fee = quote_amount * (svc.fee_bps / 10000.0)
    assert fee == expected_fee


def test_avg_cost_updates_with_multiple_buys():
    conn, user_id = make_in_memory_conn()
    svc = TradeService()

    # first buy: 1000 USDT at 100 => 10 units, avg cost 100
    trade1, pnl1 = svc.execute_market_buy(conn, user_id, "BTC", 1000.0, 100.0)

    holding = get_holding(conn, user_id, "BTC")
    assert round(holding.quantity, 6) == round(1000.0 / 100.0, 6)
    assert round(holding.avg_cost, 2) == 100.00

    # second buy: 2000 USDT at 200 => 10 units more, avg cost should be 150
    trade2, pnl2 = svc.execute_market_buy(conn, user_id, "BTC", 2000.0, 200.0)

    holding = get_holding(conn, user_id, "BTC")
    assert round(holding.quantity, 6) == round((1000.0 / 100.0) + (2000.0 / 200.0), 6)
    assert round(holding.avg_cost, 2) == 150.00


def test_realized_and_unrealized_pnl_on_sell():
    conn, user_id = make_in_memory_conn()
    svc = TradeService()

    # buy 10 units at 100
    svc.execute_market_buy(conn, user_id, "ETH", 1000.0, 100.0)
    holding = get_holding(conn, user_id, "ETH")
    assert round(holding.quantity, 6) == 10.0
    assert round(holding.avg_cost, 2) == 100.0

    # sell 4 units at 125
    trade, pnl = svc.execute_market_sell(conn, user_id, "ETH", 4.0, 125.0)

    # realized PnL: (125 - 100) * 4 = 100
    assert round(pnl.realized, 2) == 100.00

    # remaining quantity is 6, unrealized at 125: (125 - 100) * 6 = 150
    assert round(pnl.unrealized, 2) == 150.00
    assert round(pnl.total, 2) == 250.00

    # holdings should now be 6 units at same avg cost
    holding_after = get_holding(conn, user_id, "ETH")
    assert round(holding_after.quantity, 6) == 6.0
    assert round(holding_after.avg_cost, 2) == 100.0

