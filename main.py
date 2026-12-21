import os
import sys
import time

from floud.bot import FloudBot
from floud.database import CollectionDatabase
from floud.jikan import JikanCharacterImages
from floud.telegram import TelegramAPI


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("TELEGRAM_BOT_TOKEN is not set")
    database = CollectionDatabase(os.environ.get("FLOUD_DB_PATH", "floud.db"))
    api = TelegramAPI(token)
    try:
        bot_username = api.get_me().get("username", "")
    except RuntimeError as error:
        raise SystemExit(f"Cannot get bot info: {error}")
    bot = FloudBot(
        api,
        database,
        images=JikanCharacterImages(),
        bot_username=bot_username,
    )
    offset = None
    while True:
        try:
            updates = api.get_updates(offset=offset)
        except RuntimeError as error:
            print(error, file=sys.stderr)
            time.sleep(5)
            continue
        for update in updates:
            offset = update["update_id"] + 1
            try:
                bot.handle_update(update)
            except Exception as error:
                print(f"Update {update['update_id']} failed: {error}", file=sys.stderr)


if __name__ == "__main__":
    main()
