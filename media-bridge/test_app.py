import base64
import unittest
from unittest.mock import patch

from mcp.types import AudioContent, ImageContent, TextContent

import app


class MediaBridgeTests(unittest.TestCase):

    def test_audio_result_returns_actual_audio_content(self):
        payload = base64.b64encode(b"mp3-bytes").decode("ascii")
        result = app._audio_result(
            {
                "artifactId": "anime-analysis-test.mp4",
                "artifactFingerprint": "abc123",
                "startTimeSeconds": 10.0,
                "endTimeSeconds": 20.0,
                "mimeType": "audio/mpeg",
                "base64Data": payload,
            }
        )

        self.assertEqual(2, len(result.content))
        self.assertIsInstance(result.content[0], TextContent)
        self.assertIsInstance(result.content[1], AudioContent)
        self.assertEqual("audio/mpeg", result.content[1].mime_type)
        self.assertEqual(payload, result.content[1].data)

    @patch("app._post_json")
    def test_analysis_proxy_audio_calls_existing_safe_endpoint(self, post_json):
        payload = base64.b64encode(b"audio").decode("ascii")
        post_json.return_value = {
            "artifactId": "anime-analysis-test.mp4",
            "artifactFingerprint": "fingerprint",
            "startTimeSeconds": 0.0,
            "endTimeSeconds": 30.0,
            "mimeType": "audio/mpeg",
            "base64Data": payload,
        }

        result = app.get_analysis_proxy_audio("anime-analysis-test.mp4", 0, 30)

        post_json.assert_called_once_with(
            "/api/v1/media/review/audio",
            {
                "artifactType": "ANALYSIS_PROXY",
                "artifactId": "anime-analysis-test.mp4",
                "startTimeSeconds": 0,
                "endTimeSeconds": 30,
            },
        )
        self.assertIsInstance(result.content[1], AudioContent)

    def test_analysis_proxy_audio_rejects_overlong_window(self):
        with self.assertRaises(ValueError):
            app.get_analysis_proxy_audio("anime-analysis-test.mp4", 0, 45.1)

    @patch("app._post_json")
    def test_review_frames_return_image_content(self, post_json):
        encoded = base64.b64encode(b"jpeg").decode("ascii")
        post_json.return_value = {
            "artifactFingerprint": "fingerprint",
            "samples": [
                {
                    "mimeType": "image/jpeg",
                    "base64Data": encoded,
                }
            ],
        }

        result = app.get_review_frames(
            "GENERATED_VIDEO",
            "content-test.mp4",
            0,
            5,
            1,
        )

        self.assertIsInstance(result.content[0], TextContent)
        self.assertIsInstance(result.content[1], ImageContent)
        self.assertEqual("image/jpeg", result.content[1].mime_type)


if __name__ == "__main__":
    unittest.main()
