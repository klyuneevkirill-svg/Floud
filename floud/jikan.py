import json
import urllib.error
import urllib.parse
import urllib.request


ANIME_TITLES = {
    "naruto": "Naruto",
    "hunter_x_hunter": "Hunter x Hunter",
    "bleach": "Bleach",
    "made_in_abyss": "Made in Abyss",
    "attack_on_titan": "Attack on Titan",
    "demon_slayer": "Demon Slayer",
}


def matches_anime(character, anime_title):
    for anime in character.get("anime", []):
        titles = (
            anime.get("title", ""),
            anime.get("title_english", ""),
            anime.get("title_japanese", ""),
        )
        if any(
            anime_title.lower() in title.lower()
            for title in titles
            if title
        ):
            return True
    return False


def extract_character_image(payload, anime_title):
    characters = payload.get("data") or []
    if not characters:
        return None
    character = next(
        (item for item in characters if matches_anime(item, anime_title)),
        characters[0],
    )
    images = character.get("images", {}).get("jpg", {})
    return images.get("large_image_url") or images.get("image_url")


class JikanCharacterImages:
    def __init__(self, timeout=15):
        self.timeout = timeout
        self.cache = {}

    def get_image_url(self, card):
        if card.id in self.cache:
            return self.cache[card.id]
        url = self._fetch(card.search_name, ANIME_TITLES[card.universe])
        self.cache[card.id] = url
        return url

    def _fetch(self, search_name, anime_title):
        query = urllib.parse.urlencode({"q": search_name, "limit": 10})
        request = urllib.request.Request(
            f"https://api.jikan.moe/v4/characters?{query}",
            headers={"User-Agent": "FloudBot/1.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.load(response)
        except (urllib.error.URLError, ValueError):
            return None
        return extract_character_image(payload, anime_title)
