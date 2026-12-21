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
    search_name: str
    attack: int
    defense: int
    health: int
    speed: int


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


def make_card(
    card_id,
    universe,
    name,
    rarity,
    search_name,
    attack,
    defense,
    health,
    speed,
):
    return Card(
        card_id,
        universe,
        name,
        rarity,
        search_name,
        attack,
        defense,
        health,
        speed,
    )


CARDS = (
    make_card("naruto-common", "naruto", "Сакура Харуно", "common", "Sakura Haruno", 10, 8, 50, 9),
    make_card("naruto-rare", "naruto", "Наруто Узумаки", "rare", "Naruto Uzumaki", 16, 12, 80, 15),
    make_card("naruto-epic", "naruto", "Какаши Хатакэ", "epic", "Kakashi Hatake", 22, 18, 110, 20),
    make_card("naruto-legendary", "naruto", "Саске Учиха", "legendary", "Sasuke Uchiha", 32, 26, 170, 30),
    make_card("hunter-common", "hunter_x_hunter", "Леорио Палладинизм", "common", "Leorio Paladianism", 11, 9, 55, 10),
    make_card("hunter-rare", "hunter_x_hunter", "Гон Фрикс", "rare", "Gon Freecss", 15, 13, 75, 16),
    make_card("hunter-epic", "hunter_x_hunter", "Кайт", "epic", "Kaito", 21, 20, 120, 18),
    make_card("hunter-legendary", "hunter_x_hunter", "Хисока", "legendary", "Hisoka", 30, 24, 160, 32),
    make_card("bleach-common", "bleach", "Чад", "common", "Chad", 9, 10, 60, 8),
    make_card("bleach-rare", "bleach", "Ичиго Куросаки", "rare", "Ichigo Kurosaki", 17, 14, 85, 17),
    make_card("bleach-epic", "bleach", "Рукия Кучики", "epic", "Rukia Kuchiki", 23, 17, 105, 22),
    make_card("bleach-legendary", "bleach", "Кенпати Зараки", "legendary", "Kenpachi Zaraki", 34, 22, 180, 28),
    make_card("abyss-common", "made_in_abyss", "Наначи", "common", "Nanachi", 8, 12, 65, 7),
    make_card("abyss-rare", "made_in_abyss", "Рико", "rare", "Riko", 14, 15, 90, 12),
    make_card("abyss-epic", "made_in_abyss", "Рег", "epic", "Reg", 20, 21, 115, 19),
    make_card("abyss-legendary", "made_in_abyss", "Озен", "legendary", "Ozen", 29, 28, 190, 21),
    make_card("titan-common", "attack_on_titan", "Ерен Еанги", "common", "Eren Yeager", 12, 8, 55, 11),
    make_card("titan-rare", "attack_on_titan", "Микаса Аккерман", "rare", "Mikasa Ackerman", 16, 17, 80, 16),
    make_card("titan-epic", "attack_on_titan", "Армин Арлерт", "epic", "Armin Arlert", 19, 16, 100, 24),
    make_card("titan-legendary", "attack_on_titan", "Леви Аккерман", "legendary", "Levi Ackerman", 33, 25, 165, 34),
    make_card("demon-common", "demon_slayer", "Тандзиро Камадо", "common", "Tanjiro Kamado", 10, 11, 60, 10),
    make_card("demon-rare", "demon_slayer", "Нэдзуко Камадо", "rare", "Nezuko Kamado", 18, 13, 95, 14),
    make_card("demon-epic", "demon_slayer", "Зеницу Агацума", "epic", "Zenitsu Agatsuma", 24, 15, 100, 26),
    make_card("demon-legendary", "demon_slayer", "Синобу Коёно", "legendary", "Shinobu Kocho", 27, 30, 150, 25),
)

CARD_BY_ID = {card.id: card for card in CARDS}


def cards_for_universe(universe_id):
    if universe_id not in UNIVERSE_LABELS:
        raise ValueError(f"Unknown universe: {universe_id}")
    return tuple(card for card in CARDS if card.universe == universe_id)


def draw_rarity(rng=None):
    rng = rng or Random()
    return rng.choices(
        RARITY_ORDER,
        weights=[RARITIES[item].weight for item in RARITY_ORDER],
        k=1,
    )[0]


def draw_card(universe_id, rng=None):
    cards = cards_for_universe(universe_id)
    rng = rng or Random()
    rarity_id = draw_rarity(rng)
    candidates = [card for card in cards if card.rarity == rarity_id]
    return rng.choice(candidates)


def card_power(card):
    return RARITIES[card.rarity].power
