from datetime import datetime
from typing import Optional

import bcrypt

from app.config import settings
from app.domain.models import Account, User


def create_user(conn, email: str, password: str) -> User:
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (email, password_hash) VALUES (?, ?)",
        (email, password_hash),
    )
    user_id = cur.lastrowid
    cur.execute(
        "INSERT INTO accounts (user_id, cash_balance) VALUES (?, ?)",
        (user_id, settings.initial_cash),
    )
    conn.commit()
    return get_user_by_id(conn, user_id)


def get_user_by_email(conn, email: str) -> Optional[User]:
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = cur.fetchone()
    if not row:
        return None
    return User(
        id=row["id"],
        email=row["email"],
        password_hash=row["password_hash"],
        created_at=row["created_at"],
    )


def get_user_by_id(conn, user_id: int) -> Optional[User]:
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    if not row:
        return None
    return User(
        id=row["id"],
        email=row["email"],
        password_hash=row["password_hash"],
        created_at=row["created_at"],
    )


def get_account(conn, user_id: int) -> Account:
    cur = conn.cursor()
    cur.execute("SELECT * FROM accounts WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    return Account(
        user_id=row["user_id"],
        cash_balance=row["cash_balance"],
        updated_at=row["updated_at"],
    )


def update_account_balance(conn, user_id: int, new_balance: float) -> None:
    cur = conn.cursor()
    cur.execute(
        "UPDATE accounts SET cash_balance = ?, updated_at = ? WHERE user_id = ?",
        (new_balance, datetime.utcnow(), user_id),
    )
    conn.commit()


def reset_account(conn, user_id: int) -> None:
    cur = conn.cursor()
    cur.execute(
        "UPDATE accounts SET cash_balance = ?, updated_at = ? WHERE user_id = ?",
        (settings.initial_cash, datetime.utcnow(), user_id),
    )
    cur.execute("DELETE FROM holdings WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM trades WHERE user_id = ?", (user_id,))
    conn.commit()

