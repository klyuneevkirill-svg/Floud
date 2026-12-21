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

    def test_daily_reward_once_per_day(self):
        rewards = ["common"] * 5
        self.assertTrue(self.database.claim_daily("1", rewards))
        self.assertFalse(self.database.claim_daily("1", rewards))
        self.assertEqual({"common": 5}, self.database.get_scroll_counts("1"))

    def test_referral_rewards_inviter_once(self):
        rewards = ["rare"] * 10
        self.assertTrue(self.database.register_referral("1", "2", rewards))
        self.assertFalse(self.database.register_referral("1", "2", rewards))
        self.assertEqual({"rare": 10}, self.database.get_scroll_counts("1"))
        self.assertEqual({}, self.database.get_scroll_counts("2"))
        self.assertFalse(self.database.register_referral("2", "2", rewards))

    def test_promo_code_once_per_user(self):
        rewards = ["epic"] * 5
        self.assertTrue(self.database.redeem_promo("1", "FLOUD5", rewards))
        self.assertFalse(self.database.redeem_promo("1", "FLOUD5", rewards))
        self.assertEqual({"epic": 5}, self.database.get_scroll_counts("1"))
        self.assertTrue(self.database.redeem_promo("2", "FLOUD5", rewards))


if __name__ == "__main__":
    unittest.main()
