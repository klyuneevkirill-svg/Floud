from collections import Counter
from random import Random

from .cards import (
    CARD_BY_ID,
    RARITIES,
    RARITY_ORDER,
    UNIVERSE_LABELS,
    card_power,
    draw_card,
)
from .database import CollectionDatabase
from .telegram import TelegramAPI


def format_card(card):
    rarity = RARITIES[card.rarity]
    return (
        f"{card.name}\n"
        f"Вселенная: {UNIVERSE_LABELS[card.universe]}\n"
        f"Редкость: {rarity.name}\n"
        f"Сила: {card_power(card)}"
    )


def format_rarities():
    lines = ["Редкости карт:"]
    for rarity_id in RARITY_ORDER:
        rarity = RARITIES[rarity_id]
        lines.append(f"{rarity.name}: шанс {rarity.weight}%, сила {rarity.power}")
    return "\n".join(lines)


def format_collection(cards):
    if not cards:
        return "Коллекция пуста. Выберите вселенную, чтобы получить первую карту."
    counts = Counter(card.id for card in cards)
    lines = [f"Всего карт: {len(cards)}", ""]
    for card_id, count in counts.items():
        card = CARD_BY_ID[card_id]
        rarity = RARITIES[card.rarity]
        lines.append(
            f"{card.name} ×{count} — {rarity.name}, сила {card_power(card)}"
        )
    return "\n".join(lines)


class FloudBot:
    def __init__(self, api: TelegramAPI, database: CollectionDatabase, rng=None):
        self.api = api
        self.database = database
        self.rng = rng or Random()

    def handle_update(self, update):
        if "callback_query" in update:
            self.handle_callback_query(update["callback_query"])
        elif "message" in update:
            self.handle_message(update["message"])

    def handle_message(self, message):
        text = message.get("text", "")
        chat_id = message["chat"]["id"]
        if text in ("/start", "/help"):
            self.send_start_menu(chat_id)
        elif text == "/rarity":
            self.api.send_message(chat_id, format_rarities())
        elif text == "/collection":
            self.send_collection(chat_id, str(message["from"]["id"]))
        else:
            self.send_start_menu(chat_id)

    def handle_callback_query(self, query):
        callback_id = query["id"]
        data = query.get("data", "")
        chat_id = query["message"]["chat"]["id"]
        user_id = str(query["from"]["id"])
        self.api.answer_callback_query(callback_id)
        if data.startswith("universe:"):
            universe_id = data.split(":", 1)[1]
            if universe_id not in UNIVERSE_LABELS:
                self.api.send_message(chat_id, "Неизвестная вселенная. Выберите другую.")
                return
            card = draw_card(universe_id, self.rng)
            self.database.add_card(user_id, card)
            total = self.database.count(user_id)
            self.api.send_message(
                chat_id,
                f"Выпала карта!\n{format_card(card)}\n"
                f"Всего карт в коллекции: {total}.",
            )
        elif data == "rarities":
            self.api.send_message(chat_id, format_rarities())
        elif data == "collection":
            self.send_collection(chat_id, user_id)
        else:
            self.send_start_menu(chat_id)

    def send_start_menu(self, chat_id):
        keyboard = [
            [{"text": label, "callback_data": f"universe:{universe_id}"}]
            for universe_id, label in UNIVERSE_LABELS.items()
        ]
        keyboard.append(
            [
                {"text": "Редкости карт", "callback_data": "rarities"},
                {"text": "Моя коллекция", "callback_data": "collection"},
            ]
        )
        self.api.send_message(
            chat_id,
            "Выберите вселенную. Бот случайным образом выдаст карту в вашу коллекцию.",
            inline_keyboard=keyboard,
        )

    def send_collection(self, chat_id, user_id):
        cards = self.database.get_cards(user_id)
        self.api.send_message(chat_id, format_collection(cards))
