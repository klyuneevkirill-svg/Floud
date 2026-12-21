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


if __name__ == "__main__":
    unittest.main()
