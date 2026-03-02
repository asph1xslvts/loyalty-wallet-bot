from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import aiosqlite


@dataclass(slots=True)
class Card:
    """Represents a single loyalty card record."""

    id: int
    user_id: int
    store: str
    file_id: str
    created_at: str


class Database:
    """Async SQLite database access layer."""

    def __init__(self, db_path: str) -> None:
        self._db_path = db_path

    async def init(self) -> None:
        """Initialize DB schema."""
        async with aiosqlite.connect(self._db_path) as conn:
            await conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cards (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    store TEXT NOT NULL,
                    file_id TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT (datetime('now'))
                )
                """
            )
            await conn.commit()

    async def add_card(self, user_id: int, store: str, file_id: str) -> int:
        """Insert card and return new card id."""
        async with aiosqlite.connect(self._db_path) as conn:
            cursor = await conn.execute(
                """
                INSERT INTO cards (user_id, store, file_id)
                VALUES (?, ?, ?)
                """,
                (user_id, store, file_id),
            )
            await conn.commit()
            return int(cursor.lastrowid)

    async def get_user_cards(self, user_id: int) -> list[Card]:
        """Get all cards owned by user sorted by created_at DESC."""
        async with aiosqlite.connect(self._db_path) as conn:
            cursor = await conn.execute(
                """
                SELECT id, user_id, store, file_id, created_at
                FROM cards
                WHERE user_id = ?
                ORDER BY datetime(created_at) DESC, id DESC
                """,
                (user_id,),
            )
            rows = await cursor.fetchall()

        return [
            Card(
                id=row[0],
                user_id=row[1],
                store=row[2],
                file_id=row[3],
                created_at=row[4],
            )
            for row in rows
        ]

    async def get_user_card(self, card_id: int, user_id: int) -> Optional[Card]:
        """Get one card by id ensuring ownership."""
        async with aiosqlite.connect(self._db_path) as conn:
            cursor = await conn.execute(
                """
                SELECT id, user_id, store, file_id, created_at
                FROM cards
                WHERE id = ? AND user_id = ?
                """,
                (card_id, user_id),
            )
            row = await cursor.fetchone()

        if row is None:
            return None

        return Card(
            id=row[0],
            user_id=row[1],
            store=row[2],
            file_id=row[3],
            created_at=row[4],
        )

    async def delete_user_card(self, card_id: int, user_id: int) -> bool:
        """Delete card by id ensuring ownership. Returns True if deleted."""
        async with aiosqlite.connect(self._db_path) as conn:
            cursor = await conn.execute(
                """
                DELETE FROM cards
                WHERE id = ? AND user_id = ?
                """,
                (card_id, user_id),
            )
            await conn.commit()
            return cursor.rowcount > 0
