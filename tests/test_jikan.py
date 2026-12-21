import unittest

from floud.jikan import extract_character_image


class JikanTests(unittest.TestCase):
    def test_extracts_image_for_matching_anime(self):
        payload = {
            "data": [
                {
                    "anime": [{"title": "Attack on Titan"}],
                    "images": {"jpg": {"image_url": "wrong"}},
                },
                {
                    "anime": [{"title_english": "Naruto"}],
                    "images": {"jpg": {"large_image_url": "right"}},
                },
            ]
        }
        self.assertEqual("right", extract_character_image(payload, "Naruto"))

    def test_fallback_to_first_character(self):
        payload = {
            "data": [
                {
                    "anime": [],
                    "images": {"jpg": {"image_url": "first"}},
                }
            ]
        }
        self.assertEqual("first", extract_character_image(payload, "Naruto"))

    def test_empty_response(self):
        self.assertIsNone(extract_character_image({"data": []}, "Naruto"))


if __name__ == "__main__":
    unittest.main()
