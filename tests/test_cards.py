import unittest
from random import Random

from floud.cards import (
    CARDS,
    RARITIES,
    RARITY_ORDER,
    UNIVERSE_LABELS,
    card_power,
    draw_card,
)


class CardsTests(unittest.TestCase):
    def test_every_universe_has_all_rarities(self):
        for universe_id in UNIVERSE_LABELS:
            rarities = {
                card.rarity for card in CARDS if card.universe == universe_id
            }
            self.assertEqual(set(RARITY_ORDER), rarities)

    def test_rarity_weights_sum_to_100(self):
        self.assertEqual(
            100,
            sum(RARITIES[item].weight for item in RARITY_ORDER),
        )

    def test_draw_card_uses_selected_universe(self):
        for universe_id in UNIVERSE_LABELS:
            card = draw_card(universe_id, Random(7))
            self.assertEqual(universe_id, card.universe)

    def test_card_power_comes_from_rarity(self):
        card = next(card for card in CARDS if card.rarity == "legendary")
        self.assertEqual(RARITIES["legendary"].power, card_power(card))

    def test_cards_have_stats_and_search_names(self):
        for card in CARDS:
            self.assertTrue(card.search_name)
            self.assertGreater(card.attack, 0)
            self.assertGreater(card.defense, 0)
            self.assertGreater(card.health, 0)
            self.assertGreater(card.speed, 0)

    def test_unknown_universe_is_rejected(self):
        with self.assertRaises(ValueError):
            draw_card("unknown", Random(1))


if __name__ == "__main__":
    unittest.main()
