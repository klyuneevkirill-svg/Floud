from collections import Counter

from .cards import RARITIES, RARITY_ORDER, draw_rarity


PROMO_CODES = {
    "FLOUD5": 5,
    "FLOUD20": 20,
    "FLOUD25": 25,
}
DAILY_SCROLL_COUNT = 5
REFERRAL_SCROLL_COUNT = 10


def random_scroll_rewards(count, rng):
    return [draw_rarity(rng) for _ in range(count)]


def format_scroll_rewards(rewards):
    counts = Counter(rewards)
    return ", ".join(
        f"{RARITIES[rarity_id].name} ×{counts[rarity_id]}"
        for rarity_id in RARITY_ORDER
        if counts.get(rarity_id)
    )
