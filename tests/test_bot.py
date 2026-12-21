import tempfile
import unittest
from pathlib import Path
from random import Random
from unittest.mock import patch

from floud.bot import FloudBot
from floud.cards import CARD_BY_ID
from floud.database import CollectionDatabase


class FakeAPI:
    def __init__(self):
        self.messages = []
        self.answered = []

    def send_message(self, chat_id, text, inline_keyboard=None):
        self.messages.append(
            {
                "chat_id": chat_id,
                "text": text,
                "inline_keyboard": inline_keyboard,
            }
        )

    def send_photo(self, chat_id, photo, caption=None, inline_keyboard=None):
        self.messages.append(
            {
                "chat_id": chat_id,
                "text": caption,
                "photo": photo,
                "inline_keyboard": inline_keyboard,
            }
        )

    def answer_callback_query(self, callback_query_id):
        self.answered.append(callback_query_id)


class FakeImages:
    def get_image_url(self, card):
        return "https://example.com/character.jpg"


class FloudBotTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = CollectionDatabase(Path(self.temp_dir.name) / "test.db")
        self.api = FakeAPI()
        self.bot = FloudBot(
            self.api,
            self.database,
            Random(3),
            bot_username="floud_bot",
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def callback_update(self, callback_id, data):
        return {
            "callback_query": {
                "id": callback_id,
                "from": {"id": 42},
                "message": {"chat": {"id": 42}},
                "data": data,
            }
        }

    def message_update(self, text):
        return {
            "message": {
                "text": text,
                "chat": {"id": 42},
                "from": {"id": 42},
            }
        }

    def scroll_total(self, user_id):
        return sum(self.database.get_scroll_counts(user_id).values())

    def test_universe_callback_awards_card(self):
        self.bot.handle_update(self.callback_update("callback-1", "universe:naruto"))
        self.assertEqual(1, self.database.count("42"))
        self.assertEqual(["callback-1"], self.api.answered)
        self.assertIn("Выпала карта!", self.api.messages[-1]["text"])

    def test_duplicate_awards_shard_only(self):
        card = CARD_BY_ID["naruto-common"]
        self.database.add_card("42", card)
        with patch("floud.bot.draw_card", return_value=card):
            self.bot.handle_update(
                self.callback_update("callback-2", "universe:naruto")
            )
        self.assertEqual(1, self.database.count("42"))
        self.assertEqual(1, self.database.get_shard_counts("42")["common"])
        self.assertIn("Карта повторяется!", self.api.messages[-1]["text"])
        self.assertIsNone(self.api.messages[-1]["inline_keyboard"])

    def test_start_sends_universe_keyboard(self):
        self.bot.handle_update(self.message_update("/start"))
        keyboard = self.api.messages[-1]["inline_keyboard"]
        self.assertEqual(9, len(keyboard))
        self.assertEqual("universe:naruto", keyboard[0][0]["callback_data"])
        self.assertEqual("shards", keyboard[-2][0]["callback_data"])
        self.assertEqual("daily", keyboard[-1][0]["callback_data"])

    def test_empty_collection(self):
        self.bot.handle_update(self.message_update("/collection"))
        self.assertIn("Коллекция пуста", self.api.messages[-1]["text"])

    def test_craft_scroll_callback(self):
        for _ in range(10):
            self.database.add_shard("42", "rare")
        self.bot.handle_update(self.callback_update("callback-3", "craft:rare"))
        self.assertEqual(0, self.database.get_shard_counts("42")["rare"])
        self.assertEqual({"rare": 1}, self.database.get_scroll_counts("42"))
        self.assertIn("скрафчен", self.api.messages[-1]["text"])

    def test_shards_screen_offers_craft(self):
        for _ in range(10):
            self.database.add_shard("42", "legendary")
        self.bot.handle_update(self.message_update("/shards"))
        keyboard = self.api.messages[-1]["inline_keyboard"]
        self.assertEqual("craft:legendary", keyboard[0][0]["callback_data"])
        self.assertIn(
            "Легендарная: осколков 10/10",
            self.api.messages[-1]["text"],
        )

    def test_card_photo_and_stats(self):
        self.bot.images = FakeImages()
        self.bot.handle_update(self.callback_update("callback-4", "universe:naruto"))
        message = self.api.messages[-1]
        self.assertEqual("https://example.com/character.jpg", message["photo"])
        self.assertIn("Атака:", message["text"])
        self.assertIn("Защита:", message["text"])
        self.assertIn("Здоровье:", message["text"])
        self.assertIn("Скорость:", message["text"])

    def test_daily_command(self):
        self.bot.handle_update(self.message_update("/daily"))
        self.assertEqual(5, self.scroll_total("42"))
        self.assertIn("Ежедневный бонус!", self.api.messages[-1]["text"])
        self.bot.handle_update(self.message_update("/daily"))
        self.assertEqual(5, self.scroll_total("42"))
        self.assertIn("уже получен", self.api.messages[-1]["text"])

    def test_referral_link(self):
        self.bot.handle_update(self.message_update("/refer"))
        self.assertIn(
            "https://t.me/floud_bot?start=ref_42",
            self.api.messages[-1]["text"],
        )

    def test_referral_payload_rewards_inviter(self):
        self.bot.handle_update(self.message_update("/start ref_7"))
        self.assertEqual(10, self.scroll_total("7"))
        self.assertEqual(0, self.scroll_total("42"))

    def test_promo_code(self):
        self.bot.handle_update(self.message_update("/code FLOUD5"))
        self.assertEqual(5, self.scroll_total("42"))
        self.assertIn("Промокод активирован!", self.api.messages[-1]["text"])
        self.bot.handle_update(self.message_update("/code FLOUD5"))
        self.assertEqual(5, self.scroll_total("42"))
        self.assertIn("уже использовали", self.api.messages[-1]["text"])

    def test_invalid_promo_code(self):
        self.bot.handle_update(self.message_update("/code WRONG"))
        self.assertIn("Такого промокода нет", self.api.messages[-1]["text"])
        self.assertEqual(0, self.scroll_total("42"))


if __name__ == "__main__":
    unittest.main()
