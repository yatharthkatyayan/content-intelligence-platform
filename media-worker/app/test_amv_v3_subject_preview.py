"""Bounded subject preview tests without loading detector model or source assets."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from app.amv_v3_subjects import face_focus_preview
from app.main import AMVV3SubjectFocusPreviewRequest


class SubjectPreviewTest(unittest.TestCase):
    def test_detected_face_is_only_unverified_square_crop_candidate(self):
        image = np.zeros((800, 960, 3), dtype=np.uint8)
        mock_detection = {
            "bbox": np.array([200, 280, 380, 500, .93], dtype=np.float32),
            "keypoints": np.zeros((28, 3)),
        }
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "episode.mkv"
            src.touch()
            with patch("app.amv_v3_subjects._frame", return_value=image):
                with patch("app.amv_v3_subjects._detector", return_value=lambda frame: [mock_detection]):
                    out = face_focus_preview(
                        src, [100.1], min_confidence=.72, square_crop_focus_x=.5,
                    )
        self.assertEqual(out["status"], "SUGGESTIONS_REQUIRE_EDITOR_REVIEW")
        self.assertEqual(out["evidence"], "MODEL_PREDICTED_NOT_VERIFIED")
        frame = out["frames"][0]
        self.assertEqual(len(frame["candidates"]), 1)
        match = frame["candidates"][0]
        self.assertFalse(match["approved"])
        self.assertTrue(match["insideSquareCrop"])
        self.assertAlmostEqual(match["squareCropFocusX"], .2625, places=4)
        self.assertAlmostEqual(match["squareCropFocusY"], .4875, places=4)

    def test_preview_bounded_and_model_not_called_when_invalid(self):
        with self.assertRaisesRegex(ValueError, "1–5"):
            face_focus_preview(Path("not-exists.mp4"), [])
        with self.assertRaisesRegex(ValueError, "1–5"):
            face_focus_preview(Path("not-exists.mp4"), [1, 2, 3, 4, 5, 6])
        with self.assertRaisesRegex(FileNotFoundError, "not found"):
            face_focus_preview(Path("not-exists.mp4"), [3.0])
        with self.assertRaises(Exception):
            AMVV3SubjectFocusPreviewRequest(
                relativePath="../outside.mkv",
                timestampsSeconds=[],
            )


if __name__ == "__main__":
    unittest.main()
