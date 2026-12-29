"""SQLite access. Each request owns its connection and transaction."""

import sqlite3
from contextlib import closing
from pathlib import Path


class StorageError(Exception):
    """A read or write failed. Never expose driver details to the browser."""


class ReviewStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with closing(self._connect()) as db, db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    restaurant TEXT NOT NULL,
                    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
                    sentiment TEXT NOT NULL
                ) STRICT
                """
            )

    def _connect(self):
        return sqlite3.connect(self.path, timeout=5)

    def add(self, content: str, restaurant: str, rating: int, sentiment: str) -> int:
        try:
            with closing(self._connect()) as db, db:
                cur = db.execute(
                    "INSERT INTO reviews (content, restaurant, rating, sentiment) "
                    "VALUES (?, ?, ?, ?)",
                    (content, restaurant, rating, sentiment),
                )
                return cur.lastrowid
        except sqlite3.Error as exc:
            raise StorageError from exc

    def totals(self, positive: str) -> dict[str, tuple[int, int, int]]:
        try:
            with closing(self._connect()) as db:
                rows = db.execute(
                    "SELECT restaurant, COUNT(*), SUM(rating), SUM(sentiment = ?) "
                    "FROM reviews GROUP BY restaurant",
                    (positive,),
                )
                return {name: (count, total, likes) for name, count, total, likes in rows}
        except sqlite3.Error as exc:
            raise StorageError from exc
