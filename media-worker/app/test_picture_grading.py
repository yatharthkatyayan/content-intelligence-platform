import unittest
from pathlib import Path

from fastapi import HTTPException

from app import main
from app.main import CreativeRenderRequest, CreativeScene


class PictureGradingTest(unittest.TestCase):

    def test_request_defaults_to_ungraded(self):
        request = CreativeRenderRequest(
            sourceUrl="episode.mp4",
            scenes=[
                CreativeScene(
                    order=0,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=1.0,
                    sourceEndTimeSeconds=2.0,
                )
            ],
            outputName="grade-default.mp4",
        )
        self.assertEqual("NONE", request.pictureGrade)

    def test_local_anime_defaults_to_approved_g9(self):
        request = CreativeRenderRequest(
            sourceUrl="local-media:///JJK-S03E04.mkv",
            scenes=[
                CreativeScene(
                    order=0,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=1.0,
                    sourceEndTimeSeconds=2.0,
                )
            ],
            outputName="maki-g9.mp4",
        )
        self.assertEqual("PREMIUM_SDR_MAX_RICH", request.pictureGrade)

    def test_explicit_anime_grade_override_remains_authoritative(self):
        request = CreativeRenderRequest(
            sourceUrl="local-media:///JJK-S03E04.mkv",
            scenes=[
                CreativeScene(
                    order=0,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=1.0,
                    sourceEndTimeSeconds=2.0,
                )
            ],
            outputName="maki-lighter.mp4",
            pictureGrade="PREMIUM_SDR_LIGHT",
        )
        self.assertEqual("PREMIUM_SDR_LIGHT", request.pictureGrade)

    def test_approved_g9_is_burned_before_caption(self):
        graph, output = main._video_filter_with_optional_ass(
            "COVER_CROP",
            Path("caption.ass"),
            picture_grade="PREMIUM_SDR_MAX_RICH",
        )
        self.assertEqual("[captioned]", output)
        self.assertIn("eq=contrast=1.035:saturation=1.260", graph)
        self.assertLess(graph.index("eq=contrast="), graph.index("ass=filename="))

    def test_light_grade_is_before_caption_burn(self):
        graph, output = main._video_filter_with_optional_ass(
            "COVER_CROP",
            Path("caption.ass"),
            picture_grade="PREMIUM_SDR_LIGHT",
        )

        self.assertEqual("[captioned]", output)
        self.assertIn("curves=all=", graph)
        self.assertIn("eq=saturation=1.055", graph)
        self.assertIn("ass=filename=", graph)
        self.assertLess(
            graph.index("curves=all="),
            graph.index("ass=filename="),
        )

    def test_cinematic_grade_is_stronger_but_bounded(self):
        graph = main._vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_CINEMATIC",
        )
        self.assertIn("0.18/0.13", graph)
        self.assertIn("0.82/0.885", graph)
        self.assertIn("eq=saturation=1.085", graph)

    def test_rich_grade_is_stronger_than_cinematic(self):
        graph = main._vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_RICH",
        )
        self.assertIn("0.18/0.11", graph)
        self.assertIn("0.82/0.900", graph)
        self.assertIn("eq=saturation=1.110", graph)

    def test_unknown_grade_is_rejected(self):
        with self.assertRaises(HTTPException):
            main._vertical_video_filter(
                "COVER_CROP",
                picture_grade="MAKE_IT_POP",
            )


if __name__ == "__main__":
    unittest.main()
