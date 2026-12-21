import json
import urllib.error
import urllib.request


class TelegramAPI:
    def __init__(self, token, timeout=40):
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.timeout = timeout

    def call(self, method, payload=None):
        body = json.dumps(payload or {}).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/{method}",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                result = json.load(response)
        except urllib.error.HTTPError as error:
            description = f"HTTP {error.code}"
            try:
                error_payload = json.loads(error.read().decode("utf-8"))
                description = error_payload.get("description", description)
            except (ValueError, UnicodeDecodeError):
                pass
            raise RuntimeError(f"Telegram API: {description}") from None
        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Telegram API connection failed: {error.reason}"
            ) from None
        if not result.get("ok"):
            description = result.get("description", "unknown error")
            raise RuntimeError(f"Telegram API: {description}")
        return result["result"]

    def get_updates(self, offset=None):
        payload = {
            "timeout": 30,
            "allowed_updates": ["message", "callback_query"],
        }
        if offset is not None:
            payload["offset"] = offset
        return self.call("getUpdates", payload)

    def send_message(self, chat_id, text, inline_keyboard=None):
        payload = {"chat_id": chat_id, "text": text}
        if inline_keyboard is not None:
            payload["reply_markup"] = {"inline_keyboard": inline_keyboard}
        return self.call("sendMessage", payload)

    def send_photo(self, chat_id, photo, caption=None, inline_keyboard=None):
        payload = {"chat_id": chat_id, "photo": photo}
        if caption is not None:
            payload["caption"] = caption
        if inline_keyboard is not None:
            payload["reply_markup"] = {"inline_keyboard": inline_keyboard}
        return self.call("sendPhoto", payload)

    def get_me(self):
        return self.call("getMe")

    def answer_callback_query(self, callback_query_id):
        return self.call(
            "answerCallbackQuery",
            {"callback_query_id": callback_query_id},
        )
