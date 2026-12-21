from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Rarity:
    name: str
    weight: int
    power: int


@dataclass(frozen=True)
class Card:
    id: str
    universe: str
    name: str
    rarity: str


RARITY_ORDER = ("common", "rare", "epic", "legendary")
RARITIES = {
    "common": Rarity("Обычная", 60, 10),
    "rare": Rarity("Редкая", 25, 20),
    "epic": Rarity("Эпическая", 11, 35),
    "legendary": Rarity("Легендарная", 4, 50),
}

UNIVERSE_LABELS = {
    "naruto": "Наруто",
    "hunter_x_hunter": "Hunter x Hunter",
    "bleach": "Блич",
    "made_in_abyss": "Созданный в бездне",
    "attack_on_titan": "Атака титана",
    "demon_slayer": "Клинок, рассекающий демонов",
}

CARDS = (
    Card("naruto-common", "naruto", "Сакура Харуно", "common"),
    Card("naruto-rare", "naruto", "Наруто Узумаки", "rare"),
    Card("naruto-epic", "naruto", "Какаши Хатакэ", "epic"),
    Card("naruto-legendary", "naruto", "Саске Харуно", "legendary"),
    Card("hunter-common", "hunter_x_hunter", "Леви", "common"),
    Card("hunter-rare", "hunter_x_hunter", "Гон Фрикс", "rare"),
    Card("hunter-epic", "hunter_x_hunter", "Кайт", "epic"),
    Card("hunter-legendary", "hunter_x_hunter", "Хисока", "legendary"),
    Card("bleach-common", "bleach", "Тоби", "common"),
    Card("bleach-rare", "bleach", "Ичиго Куросаки", "rare"),
    Card("bleach-epic", "bleach", "Рукия Кучики", "epic"),
    Card("bleach-legendary", "bleach", "Кенпати Зараки", "legendary"),
    Card("abyss-common", "made_in_abyss", "Наначи", "common"),
    Card("abyss-rare", "made_in_abyss", "Рико", "rare"),
    Card("abyss-epic", "made_in_abyss", "Рег", "epic"),
    Card("abyss-legendary", "made_in_abyss", "Озен", "legendary"),
    Card("titan-common", "attack_on_titan", "Ерен Еанги", "common"),
    Card("titan-rare", "attack_on_titan", "Микаса Аккерман", "rare"),
    Card("titan-epic", "attack_on_titan", "Армин Арлерт", "epic"),
    Card("titan-legendary", "attack_on_titan", "Леви Аккерман", "legendary"),
    Card("demon-common", "demon_slayer", "Тандзиро Камадо", "common"),
    Card("demon-rare", "demon_slayer", "Нэдзуко Камадо", "rare"),
    Card("demon-epic", "demon_slayer", "Зеницу Агацума", "epic"),
    Card("demon-legendary", "demon_slayer", "Синобу Коёно", "legendary"),
)

CARD_BY_ID = {card.id: card for card in CARDS}


def cards_for_universe(universe_id):
    if universe_id not in UNIVERSE_LABELS:
        raise ValueError(f"Unknown universe: {universe_id}")
    return tuple(card for card in CARDS if card.universe == universe_id)


def draw_card(universe_id, rng=None):
    cards = cards_for_universe(universe_id)
    rng = rng or Random()
    rarity_id = rng.choices(
        RARITY_ORDER,
        weights=[RARITIES[item].weight for item in RARITY_ORDER],
        k=1,
    )[0]
    candidates = [card for card in cards if card.rarity == rarity_id]
    return rng.choice(candidates)


def card_power(card):
    return RARITIES[card.rarity].power
