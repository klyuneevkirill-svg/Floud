import unittest
from random import Random

from floud.cards import RARITIES
from floud.rewards import (
    PROMO_CODES,
    format_scroll_rewards,
    random_scroll_rewards,
)


class RewardsTests(unittest.TestCase):
    def test_promo_codes(self):
        self.assertEqual(
            {"FLOUD5": 5, "FLOUD20": 20, "FLOUD25": 25},
            PROMO_CODES,
        )

    def test_random_rewards(self):
        rewards = random_scroll_rewards(20, Random(1))
        self.assertEqual(20, len(rewards))
        self.assertTrue(all(rarity in RARITIES for rarity in rewards))
        self.assertTrue(format_scroll_rewards(rewards))


if __name__ == "__main__":
    unittest.main()
