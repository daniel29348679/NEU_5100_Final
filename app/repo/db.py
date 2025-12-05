import os
import sqlite3
from pathlib import Path
from typing import Callable, Iterator

from app.config import settings


def get_connection() -> sqlite3.Connection:
    db_path = Path(settings.db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    schema_path = Path(os.path.dirname(__file__)) / "schema.sql"
    with schema_path.open("r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()


def get_db() -> Iterator[sqlite3.Connection]:
    conn = get_connection()
    try:
        init_db(conn)
        yield conn
    finally:
        conn.close()

