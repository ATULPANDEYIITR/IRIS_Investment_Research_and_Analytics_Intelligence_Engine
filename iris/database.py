"""SQLite persistence for a single-workspace investment research watchlist."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

DEFAULT_WATCHLIST = ("SPY", "QQQ", "AAPL", "MSFT", "NVDA")


class Database:
    def __init__(self, path: Path | str) -> None:
        self.path = str(path)

    def connect(self) -> sqlite3.Connection:
        if self.path != ":memory:":
            Path(self.path).expanduser().parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    def initialize(self) -> None:
        with closing(self.connect()) as connection, connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS watchlist (
                    symbol TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL
                )"""
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_watchlist_created ON watchlist(created_at)"
            )
            now = datetime.now(UTC).isoformat()
            connection.executemany(
                "INSERT OR IGNORE INTO watchlist(symbol, created_at) VALUES (?, ?)",
                [(symbol, now) for symbol in DEFAULT_WATCHLIST],
            )

    def list_watchlist(self) -> list[dict[str, str]]:
        with closing(self.connect()) as connection:
            rows = connection.execute(
                "SELECT symbol, created_at FROM watchlist ORDER BY created_at, symbol"
            ).fetchall()
        return [dict(row) for row in rows]

    def add_symbol(self, symbol: str) -> bool:
        with closing(self.connect()) as connection, connection:
            cursor = connection.execute(
                "INSERT OR IGNORE INTO watchlist(symbol, created_at) VALUES (?, ?)",
                (symbol, datetime.now(UTC).isoformat()),
            )
        return cursor.rowcount == 1

    def remove_symbol(self, symbol: str) -> bool:
        with closing(self.connect()) as connection, connection:
            cursor = connection.execute("DELETE FROM watchlist WHERE symbol = ?", (symbol,))
        return cursor.rowcount == 1
