"""Read-only AMV V3 subject preview rejects arbitrary path, timestamps and options."""
import unittest
import app


class V3PreviewControlTests(unittest.TestCase):
    def setUp(self):
        self.ok = {
            "relativePath": "Anime/JJK_S02E03_EnglishDub.mkv",
            "timestampsSeconds": [618.92, 623.2],
            "minimumConfidence": 0.72,
            "squareCropFocusX": 0.5,
        }

    def test_bounded_read_only_proxy_to_media_worker(self):
        act = "media.amv-v3-subject-focus-preview"
        self.assertNotIn(act, app.MUTATING_ACTIONS)
        call = app.command_to_call(act, self.ok)
        self.assertEqual(call.method, "POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/amv-v3/subject-focus-preview"
        ))
        self.assertEqual(call.body["timestampsSeconds"], [618.92, 623.2])
        self.assertEqual(call.body["relativePath"], self.ok["relativePath"])

    def test_cannot_submit_paths_urls_commands_or_excess_frames(self):
        inputs = [
            dict(self.ok, shell="rm -rf /"),
            {**self.ok, "relativePath": "../secret.mkv"},
            {**self.ok, "relativePath": "C:/Users/secret.mkv"},
            {**self.ok, "relativePath": "http://example.com/video.mkv"},
            {**self.ok, "relativePath": "movie.txt"},
            {**self.ok, "timestampsSeconds": []},
            {**self.ok, "timestampsSeconds": [1,2,3,4,5,6]},
            {**self.ok, "timestampsSeconds": [float("nan")]},
            {**self.ok, "timestampsSeconds": ["1"]},
            {**self.ok, "minimumConfidence": 1.4},
            {**self.ok, "squareCropFocusX": -0.1},
        ]
        for invalid in inputs:
            with self.subTest(args=invalid), self.assertRaises(ValueError):
                app.command_to_call(
                    "media.amv-v3-subject-focus-preview", invalid
                )


if __name__ == "__main__":
    unittest.main()
