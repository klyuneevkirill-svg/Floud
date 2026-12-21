import sqlite3

from .cards import CARD_BY_ID


class CollectionDatabase:
    def __init__(self, path):
        self.path = path
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS collection_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    card_id TEXT NOT NULL,
                    received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_collection_entries_user_id "
                "ON collection_entries (user_id)"
            )

    def _connect(self):
        return sqlite3.connect(self.path)

    def add_card(self, user_id, card):
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO collection_entries (user_id, card_id) VALUES (?, ?)",
                (str(user_id), card.id),
            )

    def get_cards(self, user_id):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT card_id FROM collection_entries WHERE user_id = ? ORDER BY id",
                (str(user_id),),
            ).fetchall()
        return [CARD_BY_ID[row[0]] for row in rows if row[0] in CARD_BY_ID]

    def count(self, user_id):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) FROM collection_entries WHERE user_id = ?",
                (str(user_id),),
            ).fetchone()
        return row[0]
