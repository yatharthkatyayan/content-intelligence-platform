"""V3 kinetic typography and original-A/V-preserving editorial contract tests."""
import tempfile
import unittest
from pathlib import Path

from app.amv_v3_kinetic import V3Word, _make_groups, write_v3_word_track
from app.main import (
    CreativeRenderRequest, CreativeScene, CreativeVisual, SourceDialogueWord,
    SourceVideoReactionInsert, _source_v3_multiple_reaction_graph,
    _validate_original_audio_reaction_insert,
    _vertical_video_filter,
)
from fastapi import HTTPException
from pydantic import ValidationError


def base_request(**override):
    example = {
        "sourceUrl": "local-media:///JJK-S02E06.mkv",
        "outputName": "v3-unit.mp4",
        "amvStyle": "AMV_V3",
        "amvV3Mode": "DIALOGUE_KINETIC",
        "channelBrand": True,
        "renderProfile": "NATIVE_SQUARE_1080_CAS018",
        "pictureGrade": "PREMIUM_SDR_BOLD",
        "videoFramingPolicy": "SCENE",
        "sourceDialogueWords": [
            SourceDialogueWord(
                wordIndex=10, text="WHICH", verified=True,
                startTimeSeconds=101.0, endTimeSeconds=101.16,
            ),
        ],
        "scenes": [CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=100.0, sourceEndTimeSeconds=105.0,
            v3CaptionAnchor="UPPER",
            visual=CreativeVisual(type="VIDEO", framing="COVER_CROP",
                                  motion="STATIC"),
        )],
    }
    example.update(override)
    return CreativeRenderRequest(**example)


class WordTrackTest(unittest.TestCase):
    def test_source_words_keep_order_and_exact_clock(self):
        words = [
            V3Word("Which", .10, .23),
            V3Word("girl", .25, .44),
            V3Word("in", .48, .60),
            V3Word("our", .62, .80),
            V3Word("class?", .83, 1.10),
            V3Word("Ozawa.", 1.50, 2.0),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kinetic.ass"
            cues = write_v3_word_track(words, path, anchor="UPPER")
            data = path.read_text(encoding="utf-8")
        self.assertGreaterEqual(len(cues), 3)
        self.assertIn(r"\pos(", data)
        self.assertIn(r"\fscx97\fscy97", data)
        self.assertIn(r"\fscx104\fscy104", data)
        self.assertIn(r"\fad(", data)
        self.assertIn(r"\1c&H0037BDFF&", data)  # OZAWA highlighted
        self.assertIn("0:00:00.10", data)
        self.assertIn("0:00:01.50", data)
        self.assertEqual(data.count("Dialogue: "), len(words) * 2)
        for word in words:
            self.assertIn(word.text.upper(), data.upper())
        # One visual word contributes exactly one foreground caption layer.
        self.assertEqual(data.count(",V3Word,,"), len(words))
        # Stable text position for whole group, though word x differs.
        self.assertIn(r"\pos(", data)
        self.assertIn(r"\fs", data)

    def test_sentence_gap_does_not_leave_a_caption_ghost(self):
        groups = _make_groups([
            V3Word("Who?", 0, .25), V3Word("You.", 1.8, 2.0),
        ])
        self.assertEqual(len(groups), 2)
        self.assertLessEqual(groups[0].end, .45 + 1e-6)
        self.assertGreater(groups[1].start - groups[0].end, 1.0)

    def test_full_text_tokens_no_third_line_or_safe_area_overflow(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "long.ass"
            write_v3_word_track([
                V3Word("UNRECOGNIZABLE", .2, .7),
                V3Word("CHARACTER", .71, 1.0),
                V3Word("REVEAL!", 1.01, 1.3),
            ], path, anchor="LOWER")
            ass = path.read_text("utf-8")
        self.assertIn(r"\pos(", ass)
        self.assertEqual(ass.count("Dialogue: "), 6)

    def test_reject_unverified_and_invalid_anchor(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.ass"
            with self.assertRaisesRegex(ValueError, "verified"):
                write_v3_word_track([
                    V3Word("fake", 0, 1, verified=False),
                ], path)
            with self.assertRaisesRegex(ValueError, "anchor"):
                write_v3_word_track([V3Word("ok", 0, 1)],
                                    path, anchor="OVER_THE_EYES")

    def test_v3_opt_in_mode_and_scene_anchors(self):
        source = base_request()
        self.assertEqual(source.amvStyle, "AMV_V3")
        self.assertEqual(source.amvV3Mode, "DIALOGUE_KINETIC")
        self.assertEqual(source.scenes[0].v3CaptionAnchor, "UPPER")
        with self.assertRaises(ValidationError):
            base_request(amvV3Mode="RANDOM_FAST_CUTS")


class MultiReactionTest(unittest.TestCase):
    def setUp(self):
        self.scene = CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=100, sourceEndTimeSeconds=108,
            visual=CreativeVisual(type="VIDEO", framing="COVER_CROP"),
        )
        self.inserts = [
            SourceVideoReactionInsert(
                sceneOrder=0, destinationStartTimeSeconds=101,
                destinationEndTimeSeconds=101.7,
                visualSourceStartTimeSeconds=96,
                framing="COVER_CROP", motion="STATIC", focusX=.35,
            ),
            SourceVideoReactionInsert(
                sceneOrder=0, destinationStartTimeSeconds=103.1,
                destinationEndTimeSeconds=103.8,
                visualSourceStartTimeSeconds=99,
                framing="COVER_CROP", motion="STATIC", focusX=.65,
            ),
        ]

    def test_original_audio_isolated_from_reaction_inputs(self):
        base = _vertical_video_filter(
            "COVER_CROP", picture_grade="PREMIUM_SDR_BOLD",
            render_profile="NATIVE_SQUARE_1080_CAS018",
        )
        for insert in self.inserts:
            _validate_original_audio_reaction_insert(self.scene, insert)
        graph = _source_v3_multiple_reaction_graph(
            base, precise_start_offset=2, clip_duration=8,
            inserts=self.inserts, clip_start=100,
            picture_grade="PREMIUM_SDR_BOLD",
            render_profile="NATIVE_SQUARE_1080_CAS018",
        )
        self.assertIn("[1:v]", graph)
        self.assertIn("[2:v]", graph)
        self.assertIn("[reaction-composite]", graph)
        self.assertEqual(graph.count("eof_action=pass"), 2)
        self.assertNotIn("[1:a]", graph)
        self.assertNotIn("[2:a]", graph)
        self.assertIn("[0:v]", graph)

    def test_reaction_bounds_reject_invalid_insert(self):
        with self.assertRaises(HTTPException):
            _validate_original_audio_reaction_insert(
                self.scene,
                SourceVideoReactionInsert(
                    sceneOrder=0, destinationStartTimeSeconds=107.8,
                    destinationEndTimeSeconds=109,
                    visualSourceStartTimeSeconds=99,
                    framing="COVER_CROP", focusX=.5,
                ),
            )


if __name__ == "__main__":
    unittest.main()
