import sqlite3

from .cards import CARD_BY_ID, RARITIES, RARITY_ORDER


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
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS shards (
                    user_id TEXT NOT NULL,
                    rarity TEXT NOT NULL,
                    count INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY (user_id, rarity)
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS scrolls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    rarity TEXT NOT NULL,
                    crafted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_scrolls_user_id ON scrolls (user_id)"
            )

    def _connect(self):
        return sqlite3.connect(self.path)

    def add_card(self, user_id, card):
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO collection_entries (user_id, card_id) VALUES (?, ?)",
                (str(user_id), card.id),
            )

    def has_card(self, user_id, card_id):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM collection_entries "
                "WHERE user_id = ? AND card_id = ? LIMIT 1",
                (str(user_id), card_id),
            ).fetchone()
        return row is not None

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

    def add_shard(self, user_id, rarity):
        if rarity not in RARITIES:
            raise ValueError(f"Unknown rarity: {rarity}")
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO shards (user_id, rarity, count) VALUES (?, ?, 1)
                ON CONFLICT(user_id, rarity) DO UPDATE SET count = count + 1
                """,
                (str(user_id), rarity),
            )
            row = connection.execute(
                "SELECT count FROM shards WHERE user_id = ? AND rarity = ?",
                (str(user_id), rarity),
            ).fetchone()
        return row[0]

    def get_shard_counts(self, user_id):
        counts = {rarity_id: 0 for rarity_id in RARITY_ORDER}
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT rarity, count FROM shards WHERE user_id = ?",
                (str(user_id),),
            ).fetchall()
        for rarity, count in rows:
            if rarity in counts:
                counts[rarity] = count
        return counts

    def craft_scroll(self, user_id, rarity):
        if rarity not in RARITIES:
            raise ValueError(f"Unknown rarity: {rarity}")
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE shards SET count = count - 10
                WHERE user_id = ? AND rarity = ? AND count >= 10
                """,
                (str(user_id), rarity),
            )
            if cursor.rowcount != 1:
                return False
            connection.execute(
                "INSERT INTO scrolls (user_id, rarity) VALUES (?, ?)",
                (str(user_id), rarity),
            )
        return True

    def get_scroll_counts(self, user_id):
        counts = {}
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT rarity, COUNT(*) FROM scrolls "
                "WHERE user_id = ? GROUP BY rarity",
                (str(user_id),),
            ).fetchall()
        for rarity, count in rows:
            counts[rarity] = count
        return counts
