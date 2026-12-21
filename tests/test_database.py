import tempfile
import unittest
from pathlib import Path

from floud.cards import CARD_BY_ID
from floud.database import CollectionDatabase


class CollectionDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = CollectionDatabase(Path(self.temp_dir.name) / "test.db")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_cards_are_stored_per_user(self):
        card = CARD_BY_ID["naruto-common"]
        self.database.add_card("1", card)
        self.database.add_card("1", card)
        self.database.add_card("2", CARD_BY_ID["bleach-rare"])
        self.assertEqual(2, self.database.count("1"))
        self.assertEqual([card, card], self.database.get_cards("1"))
        self.assertEqual(1, self.database.count("2"))
        self.assertTrue(self.database.has_card("1", card.id))
        self.assertFalse(self.database.has_card("2", card.id))

    def test_shards_are_counted_per_rarity(self):
        self.assertEqual(1, self.database.add_shard("1", "common"))
        self.assertEqual(2, self.database.add_shard("1", "common"))
        self.assertEqual(1, self.database.add_shard("1", "rare"))
        counts = self.database.get_shard_counts("1")
        self.assertEqual(2, counts["common"])
        self.assertEqual(1, counts["rare"])
        self.assertEqual(0, counts["epic"])

    def test_ten_shards_craft_scroll(self):
        for _ in range(10):
            self.database.add_shard("1", "epic")
        self.assertFalse(self.database.craft_scroll("1", "rare"))
        self.assertTrue(self.database.craft_scroll("1", "epic"))
        self.assertEqual(0, self.database.get_shard_counts("1")["epic"])
        self.assertEqual({"epic": 1}, self.database.get_scroll_counts("1"))
        self.assertFalse(self.database.craft_scroll("1", "epic"))


if __name__ == "__main__":
    unittest.main()
