import unittest

from .episode_collection_paths import (
    episode_folder_name,
    media_collection_relative_path,
)


class EpisodeCollectionPathsTests(unittest.TestCase):
    def test_current_human_readable_jjk_folder(self):
        self.assertEqual(
            episode_folder_name("JJK", 3, 12),
            "JJK - Season 03 - Episode 12",
        )
        self.assertEqual(
            media_collection_relative_path("recaps", "JJK", 3, 12),
            "generated/recaps/JJK - Season 03 - Episode 12",
        )
        self.assertEqual(
            media_collection_relative_path("highlights", "JJK", 3, 12),
            "generated/highlights/JJK - Season 03 - Episode 12",
        )

    def test_many_episodes_stable_and_readable(self):
        self.assertEqual(
            episode_folder_name("Demon Slayer", 2, 7),
            "Demon Slayer - Season 02 - Episode 07",
        )
        self.assertEqual(
            episode_folder_name("Jujutsu Kaisen", 3, 12),
            "Jujutsu Kaisen - Season 03 - Episode 12",
        )

    def test_reject_untrusted_or_invalid_folders(self):
        for title, season, episode in (
            ("../escape", 3, 12), ("JJK\\etc", 3, 12),
            ("JJK: x", 3, 12), ("JJK", 0, 12),
            ("JJK", 3, 0), ("JJK", True, 12), ("JJK", 3, 1000),
            ("JJK ", 3, 12),
        ):
            with self.subTest(title=title, season=season, episode=episode):
                with self.assertRaises(ValueError):
                    episode_folder_name(title, season, episode)
        with self.assertRaises(ValueError):
            media_collection_relative_path("random", "JJK", 3, 12)


if __name__ == "__main__":
    unittest.main()
