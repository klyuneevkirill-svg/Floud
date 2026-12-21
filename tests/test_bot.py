import tempfile
import unittest
from pathlib import Path
from random import Random

from floud.bot import FloudBot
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

    def answer_callback_query(self, callback_query_id):
        self.answered.append(callback_query_id)


class FloudBotTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = CollectionDatabase(Path(self.temp_dir.name) / "test.db")
        self.api = FakeAPI()
        self.bot = FloudBot(self.api, self.database, Random(3))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_universe_callback_awards_card(self):
        self.bot.handle_update(
            {
                "callback_query": {
                    "id": "callback-1",
                    "from": {"id": 42},
                    "message": {"chat": {"id": 42}},
                    "data": "universe:naruto",
                }
            }
        )
        self.assertEqual(1, self.database.count("42"))
        self.assertEqual(["callback-1"], self.api.answered)
        self.assertIn("Выпала карта!", self.api.messages[-1]["text"])

    def test_start_sends_universe_keyboard(self):
        self.bot.handle_update(
            {
                "message": {
                    "text": "/start",
                    "chat": {"id": 42},
                    "from": {"id": 42},
                }
            }
        )
        keyboard = self.api.messages[-1]["inline_keyboard"]
        self.assertEqual(7, len(keyboard))
        self.assertEqual("universe:naruto", keyboard[0][0]["callback_data"])

    def test_empty_collection(self):
        self.bot.handle_update(
            {
                "message": {
                    "text": "/collection",
                    "chat": {"id": 42},
                    "from": {"id": 42},
                }
            }
        )
        self.assertIn("Коллекция пуста", self.api.messages[-1]["text"])


if __name__ == "__main__":
    unittest.main()
