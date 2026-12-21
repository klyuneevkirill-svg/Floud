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
from .rewards import (
    DAILY_SCROLL_COUNT,
    PROMO_CODES,
    REFERRAL_SCROLL_COUNT,
    format_scroll_rewards,
    random_scroll_rewards,
)
from .telegram import TelegramAPI


def format_card(card):
    rarity = RARITIES[card.rarity]
    return (
        f"{card.name}\n"
        f"Вселенная: {UNIVERSE_LABELS[card.universe]}\n"
        f"Редкость: {rarity.name}\n"
        f"Сила: {card_power(card)}\n"
        f"Атака: {card.attack}\n"
        f"Защита: {card.defense}\n"
        f"Здоровье: {card.health}\n"
        f"Скорость: {card.speed}"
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
            f"{card.name} ×{count} — {rarity.name}, сила {card_power(card)}\n"
            f"Атака: {card.attack}, защита: {card.defense}, "
            f"здоровье: {card.health}, скорость: {card.speed}"
        )
    return "\n".join(lines)


class FloudBot:
    def __init__(
        self,
        api: TelegramAPI,
        database: CollectionDatabase,
        rng=None,
        images=None,
        bot_username="",
    ):
        self.api = api
        self.database = database
        self.rng = rng or Random()
        self.images = images
        self.bot_username = bot_username

    def handle_update(self, update):
        if "callback_query" in update:
            self.handle_callback_query(update["callback_query"])
        elif "message" in update:
            self.handle_message(update["message"])

    def handle_message(self, message):
        text = message.get("text", "")
        chat_id = message["chat"]["id"]
        user_id = str(message["from"]["id"])
        if text == "/start" or text.startswith("/start "):
            parts = text.split(maxsplit=1)
            if len(parts) == 2 and parts[1].startswith("ref_"):
                self.handle_referral(chat_id, user_id, parts[1][4:])
            self.send_start_menu(chat_id)
        elif text == "/help":
            self.send_start_menu(chat_id)
        elif text == "/rarity":
            self.api.send_message(chat_id, format_rarities())
        elif text == "/collection":
            self.send_collection(chat_id, user_id)
        elif text == "/shards":
            self.send_shards(chat_id, user_id)
        elif text == "/daily":
            self.grant_daily(chat_id, user_id)
        elif text == "/refer":
            self.send_referral_link(chat_id, user_id)
        elif text == "/code" or text.startswith("/code "):
            self.handle_promo_code(chat_id, user_id, text)
        else:
            self.send_start_menu(chat_id)

    def handle_callback_query(self, query):
        callback_id = query["id"]
        data = query.get("data", "")
        chat_id = query["message"]["chat"]["id"]
        user_id = str(query["from"]["id"])
        self.api.answer_callback_query(callback_id)
        if data.startswith("universe:"):
            self.handle_universe_callback(chat_id, user_id, data)
        elif data == "rarities":
            self.api.send_message(chat_id, format_rarities())
        elif data == "collection":
            self.send_collection(chat_id, user_id)
        elif data == "shards":
            self.send_shards(chat_id, user_id)
        elif data == "daily":
            self.grant_daily(chat_id, user_id)
        elif data == "refer":
            self.send_referral_link(chat_id, user_id)
        elif data.startswith("craft:"):
            self.handle_craft_callback(chat_id, user_id, data)
        else:
            self.send_start_menu(chat_id)

    def handle_universe_callback(self, chat_id, user_id, data):
        universe_id = data.split(":", 1)[1]
        if universe_id not in UNIVERSE_LABELS:
            self.api.send_message(chat_id, "Неизвестная вселенная. Выберите другую.")
            return
        card = draw_card(universe_id, self.rng)
        if self.database.has_card(user_id, card.id):
            self.handle_duplicate_card(chat_id, user_id, card)
            return
        self.database.add_card(user_id, card)
        total = self.database.count(user_id)
        text = (
            f"Выпала карта!\n{format_card(card)}\n"
            f"Всего карт в коллекции: {total}."
        )
        self.send_card_message(chat_id, card, text)

    def handle_duplicate_card(self, chat_id, user_id, card):
        rarity = RARITIES[card.rarity]
        shard_count = self.database.add_shard(user_id, card.rarity)
        text = (
            f"Карта повторяется!\n{format_card(card)}\n"
            f"Вы получаете 1 осколок редкости «{rarity.name}».\n"
            f"Осколков этой редкости: {shard_count}. Для крафта нужно 10."
        )
        keyboard = None
        if shard_count >= 10:
            text += "\nМожно скрафтить прокрут этой редкости."
            keyboard = [
                [
                    {
                        "text": f"Скрафтить прокрут ({rarity.name})",
                        "callback_data": f"craft:{card.rarity}",
                    }
                ]
            ]
        self.send_card_message(chat_id, card, text, inline_keyboard=keyboard)

    def handle_craft_callback(self, chat_id, user_id, data):
        rarity_id = data.split(":", 1)[1]
        if rarity_id not in RARITIES:
            self.api.send_message(chat_id, "Неизвестная редкость.")
            return
        rarity = RARITIES[rarity_id]
        if not self.database.craft_scroll(user_id, rarity_id):
            self.api.send_message(
                chat_id,
                f"Недостаточно осколков редкости «{rarity.name}». Нужно 10.",
            )
            return
        remaining = self.database.get_shard_counts(user_id)[rarity_id]
        self.api.send_message(
            chat_id,
            f"Прокрут редкости «{rarity.name}» скрафчен!\n"
            f"Осталось осколков этой редкости: {remaining}.",
        )

    def grant_daily(self, chat_id, user_id):
        rewards = random_scroll_rewards(DAILY_SCROLL_COUNT, self.rng)
        if not self.database.claim_daily(user_id, rewards):
            self.api.send_message(
                chat_id,
                "Ежедневный бонус уже получен сегодня. Приходите завтра.",
            )
            return
        self.api.send_message(
            chat_id,
            f"Ежедневный бонус! +{DAILY_SCROLL_COUNT} прокрутов\n"
            f"{format_scroll_rewards(rewards)}",
        )

    def send_referral_link(self, chat_id, user_id):
        if not self.bot_username:
            self.api.send_message(chat_id, "Реферальная ссылка пока недоступна.")
            return
        link = f"https://t.me/{self.bot_username}?start=ref_{user_id}"
        self.api.send_message(
            chat_id,
            f"Ваша реферальная ссылка:\n{link}\n"
            f"За каждого нового друга вы получите "
            f"{REFERRAL_SCROLL_COUNT} прокрутов.",
        )

    def handle_referral(self, chat_id, user_id, inviter_id):
        if not inviter_id or inviter_id == user_id:
            return
        rewards = random_scroll_rewards(REFERRAL_SCROLL_COUNT, self.rng)
        if not self.database.register_referral(inviter_id, user_id, rewards):
            return
        self.api.send_message(
            chat_id,
            "Спасибо, что присоединились по реферальной ссылке! "
            f"Пригласившему начислено {REFERRAL_SCROLL_COUNT} прокрутов.",
        )
        try:
            self.api.send_message(
                inviter_id,
                "Друг присоединился по вашей реферальной ссылке! "
                f"Вам начислено {REFERRAL_SCROLL_COUNT} прокрутов: "
                f"{format_scroll_rewards(rewards)}.",
            )
        except RuntimeError:
            pass

    def handle_promo_code(self, chat_id, user_id, text):
        parts = text.split(maxsplit=1)
        if len(parts) != 2:
            self.api.send_message(chat_id, "Использование: /code <промокод>")
            return
        code = parts[1].strip().upper()
        if code not in PROMO_CODES:
            self.api.send_message(chat_id, "Такого промокода нет.")
            return
        count = PROMO_CODES[code]
        rewards = random_scroll_rewards(count, self.rng)
        if not self.database.redeem_promo(user_id, code, rewards):
            self.api.send_message(chat_id, "Вы уже использовали этот промокод.")
            return
        self.api.send_message(
            chat_id,
            f"Промокод активирован! +{count} прокрутов\n"
            f"{format_scroll_rewards(rewards)}",
        )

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
        keyboard.append(
            [{"text": "Осколки и крафт", "callback_data": "shards"}]
        )
        keyboard.append(
            [
                {
                    "text": f"Ежедневные {DAILY_SCROLL_COUNT} прокрутов",
                    "callback_data": "daily",
                },
                {"text": "Пригласить друга", "callback_data": "refer"},
            ]
        )
        self.api.send_message(
            chat_id,
            "Выберите вселенную. Бот случайным образом выдаст карту в вашу коллекцию.\n"
            "Промокод можно активировать командой /code <промокод>.",
            inline_keyboard=keyboard,
        )

    def send_collection(self, chat_id, user_id):
        cards = self.database.get_cards(user_id)
        self.api.send_message(chat_id, format_collection(cards))

    def send_shards(self, chat_id, user_id):
        shard_counts = self.database.get_shard_counts(user_id)
        scroll_counts = self.database.get_scroll_counts(user_id)
        lines = ["Осколки и прокруты:"]
        keyboard = []
        for rarity_id in RARITY_ORDER:
            rarity = RARITIES[rarity_id]
            count = shard_counts[rarity_id]
            lines.append(
                f"{rarity.name}: осколков {count}/10, "
                f"прокрутов {scroll_counts.get(rarity_id, 0)}"
            )
            if count >= 10:
                keyboard.append(
                    [
                        {
                            "text": f"Скрафтить прокрут ({rarity.name})",
                            "callback_data": f"craft:{rarity_id}",
                        }
                    ]
                )
        if not keyboard:
            lines.append("\nДля крафта нужно 10 осколков одной редкости.")
        self.api.send_message(
            chat_id,
            "\n".join(lines),
            inline_keyboard=keyboard or None,
        )

    def send_card_message(self, chat_id, card, text, inline_keyboard=None):
        image_url = self.images.get_image_url(card) if self.images else None
        if image_url:
            try:
                self.api.send_photo(
                    chat_id,
                    image_url,
                    caption=text,
                    inline_keyboard=inline_keyboard,
                )
                return
            except RuntimeError:
                pass
        self.api.send_message(chat_id, text, inline_keyboard=inline_keyboard)
