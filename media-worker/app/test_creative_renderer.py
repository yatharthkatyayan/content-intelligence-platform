import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import numpy as np
import soundfile as sf

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from fastapi import HTTPException  # noqa: E402

from app import main  # noqa: E402
from app.audio_design import (  # noqa: E402
    generate_roast_bed,
    generate_roast_bed_v2,
    generate_sfx,
)
from app.speech_timing import concatenate_audio_with_pauses  # noqa: E402
from app.main import (  # noqa: E402
    CreativeRenderRequest,
    CreativeScene,
    CreativeVisual,
    NarrationBeat,
    VideoShotEdit,
    SourceVideoReactionInsert,
    VisualFinishBenchmarkRequest,
    VisualFinishBenchmarkRange,
    VISUAL_FINISH_BENCHMARK_FILTERS,
    _creative_video_encode_args,
    _shot_edit_crop_x_expression,
    _vertical_video_filter,
    finalize_creative_video,
    initial_source_timestamp,
    normalize_source_intervals,
    resolve_video_framing,
    validate_creative_scene,
    validate_visual_finish_benchmark_request,
    visual_finish_benchmark_label,
    aligned_source_dialogue_cues_for_scene,
    SourceDialogueWord,
)


class CreativeRendererTest(unittest.TestCase):

    def test_native_square_production_profiles_preserve_crop_and_subtitle_order(self):
        for name, enhanced in [
            ("NATIVE_SQUARE_1080", False),
            ("NATIVE_SQUARE_1080_CAS018", True),
        ]:
            profile = main._creative_render_profile_settings(name)
            self.assertEqual(1080, profile["width"])
            self.assertEqual(1080, profile["height"])
            self.assertEqual(
                enhanced, "cas=strength=0.18" in (profile["finishFilter"] or "")
            )
            square = _vertical_video_filter(
                "SQUARE_CINEMA",
                picture_grade="PREMIUM_SDR_LIGHT",
                focus_x=0.60,
                render_profile=name,
            )
            self.assertIn("scale=1080:1080", square)
            self.assertIn("iw*0.600000", square)
            self.assertIn("curves=all", square)
            filter_graph, output_label = main._apply_creative_finish_and_caption(
                square, "[video]", Path("captions.ass"), name
            )
            self.assertEqual("[captioned]", output_label)
            self.assertIn("ass=filename=", filter_graph)
            if enhanced:
                self.assertLess(filter_graph.index("cas=strength=0.18"),
                                filter_graph.index("ass=filename="))

    def test_square_production_rejects_legacy_static_scene_before_render(self):
        request = CreativeRenderRequest(
            scenes=[
                CreativeScene(
                    order=0,
                    type="END",
                    durationSeconds=2.0,
                    voiceoverText="Not a valid native square static scene.",
                    captionText="Not a valid native square static scene.",
                )
            ],
            outputName="test-square-static-rejection.mp4",
            renderProfile="NATIVE_SQUARE_1080",
        )
        with self.assertRaises(HTTPException) as error:
            main.render_creative(request)
        self.assertIn("requires moving", str(error.exception.detail))

    def test_visual_finish_benchmark_candidates_are_conservative_and_4k(self):
        self.assertIn(
            "scale=2160:3840:flags=lanczos",
            VISUAL_FINISH_BENCHMARK_FILTERS["lanczos"],
        )
        self.assertIn(
            "cas=strength=0.18",
            VISUAL_FINISH_BENCHMARK_FILTERS["cas018"],
        )
        self.assertIn(
            "cas=strength=0.28",
            VISUAL_FINISH_BENCHMARK_FILTERS["cas028"],
        )
        self.assertIn(
            "deband=1thr=0.012",
            VISUAL_FINISH_BENCHMARK_FILTERS["deband_cas018"],
        )

    def test_visual_finish_benchmark_rejects_unknown_candidate(self):
        request = VisualFinishBenchmarkRequest(
            inputName="short.mp4",
            ranges=[
                VisualFinishBenchmarkRange(
                    label="hook",
                    startTimeSeconds=1.0,
                    endTimeSeconds=3.0,
                )
            ],
            candidates=["unknown"],
        )

        with self.assertRaises(HTTPException):
            validate_visual_finish_benchmark_request(
                request,
                90.0,
            )

    def test_visual_finish_benchmark_rejects_large_combined_range_budget(self):
        request = VisualFinishBenchmarkRequest(
            inputName="short.mp4",
            ranges=[
                VisualFinishBenchmarkRange(
                    label=f"part-{index}",
                    startTimeSeconds=index * 10.0,
                    endTimeSeconds=index * 10.0 + 10.0,
                )
                for index in range(7)
            ],
            candidates=["lanczos"],
        )

        with self.assertRaises(HTTPException):
            validate_visual_finish_benchmark_request(
                request,
                90.0,
            )

    def test_visual_finish_benchmark_label_is_path_safe(self):
        self.assertEqual(
            "proof-block-01",
            visual_finish_benchmark_label(
                " proof block / 01 "
            ),
        )

    def test_unindexed_original_actor_sidecar_words_retain_real_source_clocks(self):
        words = [
            SourceDialogueWord(
                supplementaryTokenId="source119:ryu-dessert:1417.664:like",
                text="like", startTimeSeconds=1417.664,
                endTimeSeconds=1417.966, confidence=0.666, verified=True,
            ),
            SourceDialogueWord(
                supplementaryTokenId="source119:ryu-dessert:1418.595:to",
                text="to", startTimeSeconds=1418.595,
                endTimeSeconds=1418.676, confidence=0.481, verified=True,
            ),
            SourceDialogueWord(
                wordIndex=1506, text="now.",
                startTimeSeconds=1490.932, endTimeSeconds=1491.233,
                confidence=0.969, verified=True,
            ),
        ]
        cues = aligned_source_dialogue_cues_for_scene(
            words, 1417.5, 1419.0
        )
        # The genuine 0.629s source pause is longer than the normal 0.55s
        # semantic grouping window; retain two accurately timed cues rather
        # than inventing continuous actor speech merely to merge the words.
        self.assertEqual(2, len(cues))
        self.assertEqual(["like", "to"], [cue.text for cue in cues])
        self.assertAlmostEqual(0.164, cues[0].start_seconds, places=3)
        # The original audio has a 0.629s word gap; subtitle presentation
        # intentionally holds the previous cue up to the next cue onset to
        # avoid flashing. This does NOT shift either word's source clock.
        self.assertGreater(
            words[1].startTimeSeconds - words[0].endTimeSeconds,
            0.55,
        )
        self.assertAlmostEqual(
            cues[0].end_seconds, cues[1].start_seconds, places=3,
        )
        self.assertAlmostEqual(
            1418.595 - 1417.5, cues[1].start_seconds, places=3,
        )
        self.assertTrue(all(w.wordIndex is None for w in words[:2]))

    def test_unindexed_actor_tokens_need_unambiguous_source_identity(self):
        for fields in (
            {"text": "dessert", "verified": True},
            {"wordIndex": 1387, "supplementaryTokenId": "sidecar",
             "text": "Granite", "verified": True},
            {"supplementaryTokenId": "source119:ryu:word8",
             "text": "dessert", "verified": False},
        ):
            with self.assertRaises(ValueError):
                SourceDialogueWord(
                    startTimeSeconds=1.0,
                    endTimeSeconds=1.4,
                    **fields,
                )

    def test_whisperx_words_build_stable_phrase_captions(self):
        words = [
            SourceDialogueWord(
                wordIndex=0, text="Drink",
                startTimeSeconds=10.20, endTimeSeconds=10.55, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=1, text="Nozarashi!",
                startTimeSeconds=10.65, endTimeSeconds=11.20, confidence=0.98
            ),
            SourceDialogueWord(
                wordIndex=2, text="Move",
                startTimeSeconds=11.90, endTimeSeconds=12.20, confidence=0.97
            ),
        ]

        cues = aligned_source_dialogue_cues_for_scene(words, 10.0, 13.0)

        self.assertEqual(2, len(cues))
        self.assertEqual("Drink Nozarashi!", cues[0].text)
        self.assertEqual("Move", cues[1].text)
        self.assertAlmostEqual(0.20, cues[0].start_seconds, places=6)
        self.assertAlmostEqual(1.85, cues[0].end_seconds, places=6)
        self.assertAlmostEqual(1.90, cues[1].start_seconds, places=6)
        self.assertAlmostEqual(2.85, cues[1].end_seconds, places=6)

    def test_whisperx_overlapping_alternative_tokens_are_deduplicated(self):
        words = [
            SourceDialogueWord(
                wordIndex=0, text="The",
                startTimeSeconds=20.00, endTimeSeconds=20.12, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=1, text="people",
                startTimeSeconds=20.20, endTimeSeconds=20.52, confidence=0.20
            ),
            SourceDialogueWord(
                wordIndex=2, text="people's",
                startTimeSeconds=20.26, endTimeSeconds=20.68, confidence=0.91
            ),
            SourceDialogueWord(
                wordIndex=3, text="wishes",
                startTimeSeconds=20.72, endTimeSeconds=21.05, confidence=0.95
            ),
        ]

        cues = aligned_source_dialogue_cues_for_scene(words, 20.0, 22.0)

        self.assertEqual(1, len(cues))
        self.assertEqual("The people's wishes", cues[0].text)
        self.assertNotIn("people people's", cues[0].text.lower())

    def test_verified_source_words_are_not_heuristically_deduplicated(self):
        words = [
            SourceDialogueWord(
                wordIndex=0, text="Star",
                startTimeSeconds=25.00, endTimeSeconds=25.20, confidence=0.99, verified=True
            ),
            SourceDialogueWord(
                wordIndex=1, text="Plasma",
                startTimeSeconds=25.21, endTimeSeconds=25.45, confidence=0.99, verified=True
            ),
            SourceDialogueWord(
                wordIndex=2, text="Vessel.",
                startTimeSeconds=25.46, endTimeSeconds=25.80, confidence=0.99, verified=True
            ),
        ]

        cues = aligned_source_dialogue_cues_for_scene(words, 25.0, 26.0)

        self.assertEqual(1, len(cues))
        self.assertEqual("Star Plasma Vessel.", cues[0].text)

    def test_source_phrase_is_held_through_short_pause_without_karaoke_growth(self):
        words = [
            SourceDialogueWord(
                wordIndex=0, text="This",
                startTimeSeconds=30.00, endTimeSeconds=30.18, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=1, text="sword",
                startTimeSeconds=30.22, endTimeSeconds=30.48, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=2, text="wasn't",
                startTimeSeconds=30.53, endTimeSeconds=30.80, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=3, text="constant",
                startTimeSeconds=30.86, endTimeSeconds=31.20, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=4, text="release",
                startTimeSeconds=31.42, endTimeSeconds=31.72, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=5, text="type.",
                startTimeSeconds=31.77, endTimeSeconds=32.05, confidence=0.99
            ),
        ]

        cues = aligned_source_dialogue_cues_for_scene(words, 30.0, 33.0)

        self.assertEqual(2, len(cues))
        self.assertEqual("This sword wasn't constant", cues[0].text)
        self.assertEqual("release type.", cues[1].text)
        self.assertAlmostEqual(0.0, cues[0].start_seconds, places=6)
        self.assertAlmostEqual(1.42, cues[0].end_seconds, places=6)
        self.assertAlmostEqual(1.42, cues[1].start_seconds, places=6)

    def test_source_dialogue_rebalances_single_word_tail_into_natural_phrase(self):
        words = [
            SourceDialogueWord(
                wordIndex=0, text="The",
                startTimeSeconds=40.00, endTimeSeconds=40.15, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=1, text="other",
                startTimeSeconds=40.18, endTimeSeconds=40.34, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=2, text="faction",
                startTimeSeconds=40.37, endTimeSeconds=40.62, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=3, text="uses",
                startTimeSeconds=40.65, endTimeSeconds=40.85, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=4, text="money.",
                startTimeSeconds=40.88, endTimeSeconds=41.20, confidence=0.99
            ),
        ]

        cues = aligned_source_dialogue_cues_for_scene(words, 40.0, 42.0)

        self.assertEqual(2, len(cues))
        self.assertEqual("The other faction", cues[0].text)
        self.assertEqual("uses money.", cues[1].text)

    def test_render_profile_defaults_to_standard_1080(self):
        request = CreativeRenderRequest(
            sourceUrl="https://www.youtube.com/watch?v=episode",
            scenes=[
                CreativeScene(
                    order=1,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=1.0,
                    sourceEndTimeSeconds=2.0,
                )
            ],
            outputName="render-profile-default.mp4",
        )

        self.assertEqual("STANDARD_1080", request.renderProfile)


    def test_premium_4k_filter_renders_native_canvas_and_cas_before_caption(self):
        graph, video_map = main._video_filter_with_optional_ass(
            "COVER_CROP",
            Path("caption.ass"),
            motion="PUSH_IN",
            duration_seconds=2.0,
            picture_grade="PREMIUM_SDR_RICH",
            focus_x=0.5,
            focus_y=0.46,
            zoom_scale=1.045,
            render_profile="PREMIUM_4K_CAS018",
        )

        self.assertEqual("[captioned]", video_map)
        self.assertIn("max(2160/iw,3840/ih)", graph)
        self.assertIn("crop=2160:3840", graph)
        self.assertIn("cas=strength=0.18", graph)
        self.assertIn("ass=filename=", graph)
        self.assertLess(
            graph.index("cas=strength=0.18"),
            graph.index("ass=filename="),
        )


    def test_premium_4k_portrait_filter_uses_4k_background_and_foreground(self):
        graph = _vertical_video_filter(
            "PORTRAIT_CENTER",
            picture_grade="PREMIUM_SDR_RICH",
            render_profile="PREMIUM_4K_CAS018",
        )

        self.assertIn("scale=2160:3840", graph)
        self.assertIn("crop=2160:3840", graph)
        self.assertIn("scale=2160:2880", graph)
        self.assertIn("boxblur=50:10", graph)


    def test_premium_4k_encoder_profile_is_quality_first_and_footprint_aware(self):
        args = _creative_video_encode_args("PREMIUM_4K_CAS018")
        profile = main.CREATIVE_RENDER_PROFILES["PREMIUM_4K_CAS018"]

        if main.CREATIVE_VIDEO_ENCODER == "libx264":
            self.assertEqual(
                str(profile["x264Preset"]),
                args[args.index("-preset") + 1],
            )
            self.assertEqual(
                str(profile["x264Crf"]),
                args[args.index("-crf") + 1],
            )
            self.assertEqual("veryfast", str(profile["x264Preset"]))
            self.assertEqual("2", str(profile["x264Threads"]))
            self.assertEqual("2", args[args.index("-threads") + 1])
        else:
            self.assertEqual(
                str(profile["nvencCq"]),
                args[args.index("-cq") + 1],
            )


    def test_picture_grade_defaults_to_none(self):
        request = CreativeRenderRequest(
            sourceUrl="https://www.youtube.com/watch?v=episode",
            scenes=[
                CreativeScene(
                    order=1,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=1.0,
                    sourceEndTimeSeconds=2.0,
                )
            ],
            outputName="grade-default.mp4",
        )

        self.assertEqual("NONE", request.pictureGrade)

    def test_picture_grade_is_applied_before_caption_burn(self):
        graph, video_map = main._video_filter_with_optional_ass(
            "COVER_CROP",
            Path("caption.ass"),
            picture_grade="PREMIUM_SDR_LIGHT",
        )

        self.assertEqual("[captioned]", video_map)
        self.assertIn("curves=all=", graph)
        self.assertIn("eq=saturation=1.055", graph)
        self.assertIn("ass=filename=", graph)
        self.assertLess(
            graph.index("curves=all="),
            graph.index("ass=filename="),
        )

    def test_cinematic_picture_grade_uses_stronger_but_bounded_curve(self):
        graph = _vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_CINEMATIC",
        )

        self.assertIn("0.18/0.13", graph)
        self.assertIn("0.82/0.885", graph)
        self.assertIn("eq=saturation=1.085", graph)

    def test_expanded_picture_grades_include_stronger_and_mood_variants(self):
        bold = _vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_BOLD",
        )
        deep = _vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_DEEP",
        )
        vivid = _vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_VIVID",
        )
        cool = _vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_COOL_DRAMA",
        )
        warm = _vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_WARM_DRAMA",
        )
        max_rich = _vertical_video_filter(
            "COVER_CROP",
            picture_grade="PREMIUM_SDR_MAX_RICH",
        )

        self.assertIn("saturation=1.165", bold)
        self.assertIn("0.16/0.065", deep)
        self.assertIn("saturation=1.220", vivid)
        self.assertIn("colorbalance=", cool)
        self.assertIn("bs=0.025", cool)
        self.assertIn("colorbalance=", warm)
        self.assertIn("rs=0.020", warm)
        self.assertIn("saturation=1.260", max_rich)


    def test_picture_grade_rejects_unknown_profile(self):
        with self.assertRaises(HTTPException):
            _vertical_video_filter(
                "COVER_CROP",
                picture_grade="MAKE_IT_POP",
            )

    def test_video_framing_defaults_to_non_destructive_fit_blur(self):
        request = CreativeRenderRequest(
            sourceUrl="https://www.youtube.com/watch?v=episode",
            scenes=[
                CreativeScene(
                    order=1,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=12.25,
                    sourceEndTimeSeconds=18.75,
                )
            ],
            outputName="anime-short.mp4",
        )

        self.assertEqual("FIT_BLUR", request.videoFramingPolicy)
        self.assertIn("boxblur", _vertical_video_filter("FIT_BLUR"))

    def test_scene_policy_allows_explicit_cover_crop_for_video(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="COVER_CROP",
                motion="STATIC",
            ),
        )

        validate_creative_scene(scene)
        self.assertEqual(
            "COVER_CROP",
            resolve_video_framing(scene, "SCENE"),
        )
        self.assertNotIn("boxblur", _vertical_video_filter("COVER_CROP"))


    def test_scene_policy_supports_portrait_center_for_video(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="PORTRAIT_CENTER",
                motion="STATIC",
            ),
        )

        validate_creative_scene(scene)
        self.assertEqual(
            "PORTRAIT_CENTER",
            resolve_video_framing(scene, "SCENE"),
        )
        portrait_filter = _vertical_video_filter("PORTRAIT_CENTER")
        self.assertIn("crop='ih*3/4'", portrait_filter)
        self.assertIn("scale=1080:1440", portrait_filter)
        self.assertIn("boxblur", portrait_filter)

    def test_square_cinema_is_a_square_active_window_inside_vertical_canvas(self):
        scene = CreativeScene(
            order=2,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=1135.0,
            sourceEndTimeSeconds=1142.0,
            voiceoverText="A valid square narration test.",
            captionText="A valid square narration test.",
            visual=CreativeVisual(
                type="VIDEO",
                framing="SQUARE_CINEMA",
                motion="STATIC",
            ),
        )
        validate_creative_scene(scene)
        self.assertEqual(
            "SQUARE_CINEMA", resolve_video_framing(scene, "SCENE")
        )
        graph = _vertical_video_filter("SQUARE_CINEMA")
        self.assertIn("split=2[bg][fg]", graph)
        self.assertIn("crop='min(iw,ih)'", graph)
        self.assertIn("scale=1080:1080", graph)
        self.assertIn("boxblur", graph)
        self.assertIn("overlay=(W-w)/2:(H-h)/2", graph)
        self.assertIn("format=yuv420p[video]", graph)

    def test_square_cinema_keeps_source_focus_and_rejects_mixed_edits(self):
        square = VideoShotEdit(
            sceneOrder=4,
            startTimeSeconds=20.0,
            endTimeSeconds=25.0,
            framing="SQUARE_CINEMA",
            motion="STATIC",
            focusX=0.67,
        )
        graph = main._vertical_video_filter_with_shot_edits(
            20.0, 4.0, [square],
        )
        self.assertIn("iw*0.670000", graph)
        self.assertIn("scale=1080:1080", graph)
        self.assertNotIn("[widebase]", graph)

        portrait = VideoShotEdit(
            sceneOrder=4,
            startTimeSeconds=22.0,
            endTimeSeconds=25.0,
            framing="PORTRAIT_CENTER",
            motion="STATIC",
            focusX=0.5,
        )
        with self.assertRaises(HTTPException):
            main._vertical_video_filter_with_shot_edits(
                20.0, 5.0, [square, portrait],
            )
        with self.assertRaises(HTTPException):
            _vertical_video_filter("SQUARE_CINEMA", motion="PAN_LEFT")

    def test_square_play_source_camera_cuts_respect_seek_preroll_clock(self):
        # The worker starts decoding 3s before the selected actor scene and
        # applies trim AFTER crop composition. A scene-local cut at +1.793s
        # must therefore switch focal position at filter t=4.793s.
        edits = [
            VideoShotEdit(
                sceneOrder=9, startTimeSeconds=1433.015,
                endTimeSeconds=1434.808, framing="SQUARE_CINEMA",
                motion="STATIC", focusX=0.70,
            ),
            VideoShotEdit(
                sceneOrder=9, startTimeSeconds=1434.808,
                endTimeSeconds=1436.9, framing="SQUARE_CINEMA",
                motion="STATIC", focusX=0.5,
            ),
        ]
        graph = main._vertical_video_filter_with_shot_edits(
            1433.015, 3.685, edits,
            picture_grade="PREMIUM_SDR_CINEMATIC",
            render_profile="NATIVE_SQUARE_1080_CAS018",
            pretrim_offset_seconds=3.0,
        )
        self.assertIn("iw*0.700000", graph)
        self.assertIn("if(gte(t,4.793000)", graph)
        self.assertNotIn("if(gte(t,1.793000)", graph)
        self.assertIn("scale=1080:1080", graph)
        self.assertIn("curves=all", graph)
        # NARRATION_OVER_SOURCE performs no input-preroll trim.
        direct_graph = main._vertical_video_filter_with_shot_edits(
            1433.015, 3.685, edits, render_profile="NATIVE_SQUARE_1080",
        )
        self.assertIn("if(gte(t,1.793000)", direct_graph)
        with self.assertRaises(ValueError):
            main._vertical_video_filter_with_shot_edits(
                1433.015, 3.685, edits, pretrim_offset_seconds=-1.0,
            )

    def test_square_shot_cuts_update_focal_position_without_ratio_change(self):
        first = VideoShotEdit(
            sceneOrder=4,
            startTimeSeconds=100.2,
            endTimeSeconds=104.2,
            framing="SQUARE_CINEMA",
            motion="STATIC",
            focusX=0.40,
        )
        second = VideoShotEdit(
            sceneOrder=4,
            startTimeSeconds=104.2,
            endTimeSeconds=108.2,
            framing="SQUARE_CINEMA",
            motion="STATIC",
            focusX=0.60,
        )
        graph = main._vertical_video_filter_with_shot_edits(
            100.0, 8.0, [first, second],
            picture_grade="PREMIUM_SDR_LIGHT",
        )
        self.assertIn("crop='min(iw,ih)'", graph)
        self.assertIn("iw*0.400000", graph)
        self.assertIn("iw*0.600000", graph)
        self.assertIn("gte(t,4.200000)", graph)
        self.assertIn("scale=1080:1080", graph)
        self.assertIn("overlay=(W-w)/2:(H-h)/2", graph)
        self.assertIn("eq=saturation=1.055", graph)
        self.assertNotIn("[widebase]", graph)

    def test_square_shot_edit_boundary_gap_or_overlap_fails_closed(self):
        first = VideoShotEdit(
            sceneOrder=4,
            startTimeSeconds=100.2,
            endTimeSeconds=104.2,
            framing="SQUARE_CINEMA",
            motion="STATIC",
            focusX=0.40,
        )
        for shifted_start in (104.7, 103.7):
            bad = VideoShotEdit(
                sceneOrder=4,
                startTimeSeconds=shifted_start,
                endTimeSeconds=108.2,
                framing="SQUARE_CINEMA",
                motion="STATIC",
                focusX=0.60,
            )
            with self.subTest(start=shifted_start):
                with self.assertRaises(HTTPException) as context:
                    main._vertical_video_filter_with_shot_edits(
                        100.0, 8.0, [first, bad],
                    )
                self.assertEqual(400, context.exception.status_code)

    def test_square_cinema_permits_only_normalized_narration_lead_in(self):
        square = VideoShotEdit(
            sceneOrder=1,
            startTimeSeconds=1160.2,
            endTimeSeconds=1169.2,
            framing="SQUARE_CINEMA",
            motion="STATIC",
            focusX=0.5,
        )
        # The unverified NARRATION_OVER_SOURCE visual gets 0.20s of
        # leading source padding; its approved edit does not move.
        graph = main._vertical_video_filter_with_shot_edits(
            1160.0, 6.43, [square]
        )
        self.assertIn("scale=1080:1080", graph)

        # A longer unmatched leading interval is not a safe normalization
        # handle, and a trim past an approved edit must not silently pass.
        with self.assertRaises(HTTPException):
            main._vertical_video_filter_with_shot_edits(
                1159.9, 6.43, [square]
            )
        with self.assertRaises(HTTPException):
            main._vertical_video_filter_with_shot_edits(
                1160.3, 6.43, [square]
            )
        with self.assertRaises(HTTPException):
            main._vertical_video_filter_with_shot_edits(
                1160.0, 9.4, [square]
            )

    def test_video_pan_requires_portrait_framing(self):
        invalid_scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="FIT_BLUR",
                motion="PAN_LEFT",
            ),
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(invalid_scene)

        valid_scene = CreativeScene(
            order=2,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="PORTRAIT_CENTER",
                motion="PAN_RIGHT",
            ),
        )

        validate_creative_scene(valid_scene)
        pan_filter = _vertical_video_filter(
            "PORTRAIT_CENTER",
            motion="PAN_RIGHT",
            duration_seconds=3.0,
        )
        self.assertIn("t/3.000000", pan_filter)

    def test_portrait_left_and_right_use_distinct_crop_anchors(self):
        left_filter = _vertical_video_filter("PORTRAIT_LEFT")
        right_filter = _vertical_video_filter("PORTRAIT_RIGHT")

        self.assertIn("max(0,min(iw-ih*3/4,0))", left_filter)
        self.assertIn("max(0,min(iw-ih*3/4,iw-ih*3/4))", right_filter)

    def test_shot_edit_focus_x_centers_crop_on_detected_subject(self):
        edit = VideoShotEdit(
            sceneOrder=2,
            startTimeSeconds=10.0,
            endTimeSeconds=12.0,
            framing="PORTRAIT_RIGHT",
            motion="STATIC",
            focusX=0.72,
        )

        expression = _shot_edit_crop_x_expression(
            10.0,
            2.0,
            [edit],
        )

        self.assertIn("iw*0.720000", expression)
        self.assertIn("ih*3/4/2", expression)

    def test_shot_edit_pan_stays_anchored_near_detected_subject(self):
        edit = VideoShotEdit(
            sceneOrder=2,
            startTimeSeconds=10.0,
            endTimeSeconds=12.0,
            framing="PORTRAIT_CENTER",
            motion="PAN_RIGHT",
            focusX=0.33,
        )

        expression = _shot_edit_crop_x_expression(
            10.0,
            2.0,
            [edit],
        )

        self.assertIn("iw*0.330000", expression)
        self.assertIn("*0.18", expression)

    def test_mixed_wide_and_portrait_shot_edits_keep_source_scene_continuous(self):
        edits = [
            VideoShotEdit(
                sceneOrder=6,
                startTimeSeconds=1061.2,
                endTimeSeconds=1063.271,
                framing="FIT_BLUR",
                motion="STATIC",
            ),
            VideoShotEdit(
                sceneOrder=6,
                startTimeSeconds=1063.271,
                endTimeSeconds=1065.2,
                framing="PORTRAIT_RIGHT",
                motion="STATIC",
                focusX=0.616,
            ),
        ]
        graph = main._vertical_video_filter_with_shot_edits(
            1061.2,
            4.0,
            edits,
            picture_grade="PREMIUM_SDR_MAX_RICH",
        )
        self.assertIn("split=3[bg][fit][fg]", graph)
        self.assertIn("force_original_aspect_ratio=decrease", graph)
        self.assertIn("between(t,0.000000,2.071000)", graph)
        self.assertIn("enable='not(min(1,", graph)
        self.assertIn("iw*0.616000", graph)
        self.assertIn("format=yuv420p[video]", graph)

    def test_portrait_only_shot_edits_retain_existing_graph(self):
        edit = VideoShotEdit(
            sceneOrder=8,
            startTimeSeconds=1077.118,
            endTimeSeconds=1078.578,
            framing="PORTRAIT_CENTER",
            motion="STATIC",
            focusX=0.5,
        )
        graph = main._vertical_video_filter_with_shot_edits(
            1075.3, 6.0, [edit],
        )
        self.assertIn("split=2[bg][fg]", graph)
        self.assertNotIn("[widebase]", graph)

    def test_narration_over_source_applies_shot_edit_focus(self):
        scene = CreativeScene(
            order=4,
            type="NARRATION_OVER_SOURCE",
            voiceoverText="This is the roast.",
            captionText="This is the roast.",
            sourceStartTimeSeconds=20.0,
            sourceEndTimeSeconds=25.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="PORTRAIT_CENTER",
                motion="STATIC",
            ),
        )
        edit = VideoShotEdit(
            sceneOrder=4,
            startTimeSeconds=20.0,
            endTimeSeconds=25.0,
            framing="PORTRAIT_RIGHT",
            motion="STATIC",
            focusX=0.81,
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            work_dir = Path(temp_dir)
            with (
                patch.object(main, "generate_scene_voiceover"),
                patch.object(main, "get_audio_duration", return_value=2.0),
                patch.object(main, "_write_scene_caption_track", return_value=None),
                patch.object(main, "run_command") as run_mock,
            ):
                main.render_narration_over_source_scene(
                    Path("episode.mkv"),
                    scene,
                    work_dir / "scene.mp4",
                    work_dir,
                    video_shot_edits=[edit],
                )

        command = run_mock.call_args.args[0]
        filter_graph = command[command.index("-filter_complex") + 1]
        self.assertIn("iw*0.810000", filter_graph)

    def test_original_dub_reaction_insert_keeps_native_audio_and_caption_clock(self):
        scene = CreativeScene(
            order=0,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=1143.49,
            sourceEndTimeSeconds=1150.40,
            visual=CreativeVisual(type="VIDEO", framing="FIT_BLUR"),
        )
        insert = SourceVideoReactionInsert(
            sceneOrder=0,
            destinationStartTimeSeconds=1146.23,
            destinationEndTimeSeconds=1150.40,
            visualSourceStartTimeSeconds=1138.0,
            framing="PORTRAIT_CENTER",
        )
        word = SourceDialogueWord(
            wordIndex=1690,
            text="And",
            startTimeSeconds=1143.79,
            endTimeSeconds=1143.89,
            confidence=0.867,
            verified=True,
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            work_dir = Path(temp_dir)
            with (
                patch.object(main, "run_command") as run_mock,
                patch.object(
                    main, "write_source_dialogue_ass", return_value=[word],
                ),
            ):
                main.render_play_source_scene(
                    Path("episode.mkv"),
                    scene,
                    work_dir / "scene.mp4",
                    work_dir,
                    video_framing_policy="SCENE",
                    aligned_source_dialogue_words=[word],
                    video_reaction_inserts=[insert],
                    picture_grade="PREMIUM_SDR_MAX_RICH",
                )
        command = run_mock.call_args.args[0]
        filter_graph = command[command.index("-filter_complex") + 1]
        self.assertEqual(2, command.count("-i"))
        self.assertEqual("0:a:0?", command[command.index("-af") - 1])
        self.assertIn("atrim=start=3.000000:duration=6.910000", command[command.index("-af") + 1])
        self.assertIn("setpts=PTS-STARTPTS[original-video-clock]", filter_graph)
        self.assertIn("[1:v]", filter_graph)
        self.assertIn("[reaction-composite]", filter_graph)
        self.assertIn("between(t,2.740000,6.910000)", filter_graph)
        self.assertIn("PTS-STARTPTS+(2.740000)/TB", filter_graph)
        self.assertLess(
            filter_graph.index("[reaction-composite]"),
            filter_graph.index("ass=filename="),
        )

    def test_original_dub_reaction_insert_rejects_unsafe_windows(self):
        scene = CreativeScene(
            order=0,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=1143.49,
            sourceEndTimeSeconds=1150.4,
        )
        for start, end, framing in [
            (1146.2, 1151.0, "PORTRAIT_CENTER"),
            (1143.0, 1145.0, "PORTRAIT_CENTER"),
            (1146.2, 1146.25, "PORTRAIT_CENTER"),
            (1146.2, 1149.0, "COVER_CROP"),
        ]:
            with self.subTest(start=start, end=end, framing=framing):
                insert = SourceVideoReactionInsert(
                    sceneOrder=0,
                    destinationStartTimeSeconds=start,
                    destinationEndTimeSeconds=end,
                    visualSourceStartTimeSeconds=1138.0,
                    framing=framing,
                )
                with self.assertRaises(HTTPException):
                    main._validate_original_audio_reaction_insert(
                        scene, insert,
                    )

    def test_original_dub_reaction_insert_does_not_change_other_scenes(self):
        request = CreativeRenderRequest(
            sourceUrl="local-media:///episode.mkv",
            outputName="scene.mp4",
            scenes=[
                CreativeScene(
                    order=0, type="PLAY_SOURCE",
                    sourceStartTimeSeconds=1143.49,
                    sourceEndTimeSeconds=1150.4,
                ),
            ],
            videoReactionInserts=[
                SourceVideoReactionInsert(
                    sceneOrder=0,
                    destinationStartTimeSeconds=1146.23,
                    destinationEndTimeSeconds=1150.4,
                    visualSourceStartTimeSeconds=1138.0,
                ),
            ],
        )
        self.assertEqual(1, len(request.videoReactionInserts))
        self.assertEqual("PORTRAIT_CENTER", request.videoReactionInserts[0].framing)

    def test_creative_video_encoder_defaults_to_libx264_contract(self):
        with patch.object(main, "CREATIVE_VIDEO_ENCODER", "libx264"):
            args = _creative_video_encode_args()

        self.assertEqual("libx264", args[args.index("-c:v") + 1])
        self.assertIn("-crf", args)
        self.assertEqual("18", args[args.index("-crf") + 1])

    def test_creative_video_encoder_supports_quality_nvenc_contract(self):
        with (
            patch.object(main, "CREATIVE_VIDEO_ENCODER", "h264_nvenc"),
            patch.object(main, "CREATIVE_NVENC_PRESET", "p6"),
            patch.object(main, "CREATIVE_NVENC_TUNE", "hq"),
            patch.object(main, "CREATIVE_NVENC_CQ", "18"),
        ):
            args = _creative_video_encode_args()

        self.assertEqual("h264_nvenc", args[args.index("-c:v") + 1])
        self.assertEqual("p6", args[args.index("-preset") + 1])
        self.assertEqual("hq", args[args.index("-tune") + 1])
        self.assertEqual("18", args[args.index("-cq") + 1])
        self.assertEqual("0", args[args.index("-b:v") + 1])
        self.assertNotIn("-crf", args)

    def test_opening_narration_uses_first_planned_source_moment(self):
        scenes = [
            CreativeScene(
                order=1,
                type="NARRATION",
                voiceoverText="Ichigo is about to learn the truth.",
                captionText="Ichigo is about to learn the truth.",
            ),
            CreativeScene(
                order=2,
                type="PLAY_SOURCE",
                sourceStartTimeSeconds=534.0,
                sourceEndTimeSeconds=540.0,
            ),
        ]

        self.assertEqual(534.0, initial_source_timestamp(scenes))

    def test_source_intervals_receive_padding_and_trim_forward_overlap(self):
        scenes = normalize_source_intervals([
            CreativeScene(
                order=1,
                type="PLAY_SOURCE",
                sourceStartTimeSeconds=10.0,
                sourceEndTimeSeconds=14.0,
            ),
            CreativeScene(
                order=2,
                type="PLAY_SOURCE",
                sourceStartTimeSeconds=13.8,
                sourceEndTimeSeconds=18.0,
            ),
        ])

        self.assertEqual(9.8, scenes[0].sourceStartTimeSeconds)
        self.assertEqual(14.2, scenes[1].sourceStartTimeSeconds)

    def test_verified_source_dialogue_keeps_exact_source_clip_edges(self):
        source = "local-media:///source95.mkv"
        scenes = [
            CreativeScene(
                order=0, type="PLAY_SOURCE",
                sourceStartTimeSeconds=881.750,
                sourceEndTimeSeconds=885.930,
            ),
            CreativeScene(
                order=1, type="PLAY_SOURCE",
                sourceStartTimeSeconds=888.805,
                sourceEndTimeSeconds=895.930,
            ),
        ]
        request = CreativeRenderRequest(
            sourceUrl=source,
            scenes=scenes,
            outputName="source95-source-clock-test.mp4",
            sourceDialogueWords=[
                SourceDialogueWord(
                    wordIndex=0, text="Yeah.",
                    startTimeSeconds=882.144,
                    endTimeSeconds=882.387,
                    verified=True,
                ),
                SourceDialogueWord(
                    wordIndex=1, text="Guilty!",
                    startTimeSeconds=889.337,
                    endTimeSeconds=890.200,
                    verified=True,
                ),
            ],
        )
        normalized = normalize_source_intervals(
            scenes, source, caption_verified_request=request,
        )

        self.assertEqual(881.750, normalized[0].sourceStartTimeSeconds)
        self.assertEqual(885.930, normalized[0].sourceEndTimeSeconds)
        self.assertEqual(888.805, normalized[1].sourceStartTimeSeconds)
        self.assertEqual(895.930, normalized[1].sourceEndTimeSeconds)
        self.assertAlmostEqual(
            11.305,
            sum(s.sourceEndTimeSeconds - s.sourceStartTimeSeconds
                for s in normalized),
        )

    def test_unverified_or_edge_crossing_words_retain_speech_padding(self):
        source = "local-media:///source95.mkv"
        scene = CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=100.0,
            sourceEndTimeSeconds=104.0,
        )
        for word_start, word_end, verified in (
            (101.0, 101.3, False),
            (103.9, 104.2, True),
        ):
            request = CreativeRenderRequest(
                sourceUrl=source, scenes=[scene], outputName="legacy.mp4",
                sourceDialogueWords=[
                    SourceDialogueWord(
                        wordIndex=0, text="Careful",
                        startTimeSeconds=word_start,
                        endTimeSeconds=word_end,
                        verified=verified,
                    ),
                ],
            )
            normalized = normalize_source_intervals(
                [scene], source, caption_verified_request=request,
            )
            self.assertAlmostEqual(99.8, normalized[0].sourceStartTimeSeconds)
            self.assertAlmostEqual(104.2, normalized[0].sourceEndTimeSeconds)

    def test_verified_words_do_not_disable_narration_source_padding(self):
        source = "local-media:///source95.mkv"
        scene = CreativeScene(
            order=0, type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=100.0,
            sourceEndTimeSeconds=104.0,
            voiceoverText="The court has spoken.",
            captionText="The court has spoken.",
        )
        request = CreativeRenderRequest(
            sourceUrl=source, scenes=[scene], outputName="narration.mp4",
            sourceDialogueWords=[
                SourceDialogueWord(
                    wordIndex=0, text="Somebody",
                    startTimeSeconds=101.0,
                    endTimeSeconds=101.5,
                    verified=True,
                ),
            ],
        )
        normalized = normalize_source_intervals(
            [scene], source, caption_verified_request=request,
        )
        self.assertAlmostEqual(99.8, normalized[0].sourceStartTimeSeconds)
        self.assertAlmostEqual(104.2, normalized[0].sourceEndTimeSeconds)

    def test_narration_over_source_is_moving_and_receives_overlap_normalization(self):
        scenes = normalize_source_intervals([
            CreativeScene(
                order=1,
                type="PLAY_SOURCE",
                sourceStartTimeSeconds=1343.0,
                sourceEndTimeSeconds=1370.0,
            ),
            CreativeScene(
                order=2,
                type="NARRATION_OVER_SOURCE",
                sourceStartTimeSeconds=1369.9,
                sourceEndTimeSeconds=1375.0,
                voiceoverText="The attack should have ended the fight.",
                captionText="The attack should have ended the fight.",
            ),
        ])

        self.assertEqual(1370.2, scenes[1].sourceStartTimeSeconds)
        validate_creative_scene(scenes[1])

    def test_source_interval_normalization_tracks_each_video_source_independently(self):
        episode_two = "local-media:///episode-2.mkv"
        episode_three = "local-media:///episode-3.mkv"

        scenes = normalize_source_intervals(
            [
                CreativeScene(
                    order=1,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=100.0,
                    sourceEndTimeSeconds=110.0,
                    visual=CreativeVisual(
                        type="VIDEO",
                        source=episode_two,
                        framing="FIT_BLUR",
                        motion="STATIC",
                    ),
                ),
                CreativeScene(
                    order=2,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=5.0,
                    sourceEndTimeSeconds=10.0,
                    visual=CreativeVisual(
                        type="VIDEO",
                        source=episode_three,
                        framing="FIT_BLUR",
                        motion="STATIC",
                    ),
                ),
                CreativeScene(
                    order=3,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=109.9,
                    sourceEndTimeSeconds=114.0,
                    visual=CreativeVisual(
                        type="VIDEO",
                        source=episode_two,
                        framing="FIT_BLUR",
                        motion="STATIC",
                    ),
                ),
            ]
        )

        self.assertAlmostEqual(99.8, scenes[0].sourceStartTimeSeconds)
        self.assertAlmostEqual(4.8, scenes[1].sourceStartTimeSeconds)
        self.assertAlmostEqual(110.2, scenes[2].sourceStartTimeSeconds)

    def test_cross_episode_scene_can_supply_video_source_without_request_source_url(self):
        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=10.0,
            sourceEndTimeSeconds=15.0,
            voiceoverText="Cross episode narration.",
            captionText="Cross episode narration.",
            visual=CreativeVisual(
                type="VIDEO",
                source="local-media:///episode-3.mkv",
                framing="PORTRAIT_CENTER",
                motion="STATIC",
            ),
        )

        request = CreativeRenderRequest(
            scenes=[scene],
            outputName="cross-episode.mp4",
        )

        self.assertEqual(
            "local-media:///episode-3.mkv",
            main.scene_video_source_reference(
                request.scenes[0],
                request.sourceUrl,
            ),
        )

    def test_source_dialogue_words_can_be_resolved_per_episode_source(self):
        episode_two = "local-media:///episode-2.mkv"
        episode_three = "local-media:///episode-3.mkv"
        episode_two_words = [
            SourceDialogueWord(
                wordIndex=1,
                text="wear",
                startTimeSeconds=137.0,
                endTimeSeconds=137.2,
                confidence=0.99,
                verified=True,
            )
        ]
        episode_three_words = [
            SourceDialogueWord(
                wordIndex=2,
                text="sleep",
                startTimeSeconds=432.0,
                endTimeSeconds=432.3,
                confidence=0.99,
                verified=True,
            )
        ]

        request = CreativeRenderRequest(
            scenes=[
                CreativeScene(
                    order=1,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=136.0,
                    sourceEndTimeSeconds=139.0,
                    visual=CreativeVisual(
                        type="VIDEO",
                        source=episode_two,
                        framing="FIT_BLUR",
                        motion="STATIC",
                    ),
                )
            ],
            outputName="cross-episode-captions.mp4",
            sourceDialogueWordsBySource={
                episode_two: episode_two_words,
                episode_three: episode_three_words,
            },
        )

        self.assertEqual(
            episode_two_words,
            main.source_dialogue_words_for_source(request, episode_two),
        )
        self.assertEqual(
            episode_three_words,
            main.source_dialogue_words_for_source(request, episode_three),
        )


    def test_narration_over_source_allows_editorial_caption_text(self):
        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=1355.0,
            sourceEndTimeSeconds=1370.0,
            voiceoverText=(
                "Bro did not find an opening. "
                "He manufactured one."
            ),
            captionText="HE BUILT THE OPENING.",
        )

        validate_creative_scene(scene)

    def test_narration_over_source_holds_last_frame_when_tts_exceeds_window(self):
        import tempfile

        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=1355.0,
            sourceEndTimeSeconds=1360.0,
            voiceoverText="The attack should have ended the fight.",
            captionText="The attack should have ended the fight.",
        )

        with tempfile.TemporaryDirectory() as temp_dir, \
                patch.object(main, "generate_voiceover"), \
                patch.object(main, "get_audio_duration", return_value=6.0), \
                patch.object(main, "run_command") as run_mock:
            main.render_narration_over_source_scene(
                Path(temp_dir) / "episode.mp4",
                scene,
                Path(temp_dir) / "out.mp4",
                Path(temp_dir),
                narration_playback_rate=1.5,
            )

        command = run_mock.call_args.args[0]
        command_text = " ".join(str(part) for part in command)
        self.assertIn("tpad=stop_mode=clone:stop_duration=1.000000", command_text)
        self.assertNotIn("-stream_loop", command)
        self.assertIn("-t", command)
        self.assertIn("5.0", command)
        self.assertIn("6.0", command)

    def test_narration_over_source_never_uses_stream_loop(self):
        import tempfile

        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=1355.0,
            sourceEndTimeSeconds=1362.0,
            voiceoverText="The attack should have ended the fight.",
            captionText="The attack should have ended the fight.",
        )

        with tempfile.TemporaryDirectory() as temp_dir, \
                patch.object(main, "generate_voiceover"), \
                patch.object(main, "get_audio_duration", return_value=4.0), \
                patch.object(main, "_write_caption_track", return_value=None), \
                patch.object(main, "run_command") as run_mock:
            main.render_narration_over_source_scene(
                Path(temp_dir) / "episode.mp4",
                scene,
                Path(temp_dir) / "out.mp4",
                Path(temp_dir),
                narration_playback_rate=1.5,
            )

        commands = [call.args[0] for call in run_mock.call_args_list]
        flattened = [item for command in commands for item in command]
        self.assertNotIn("-stream_loop", flattened)

    def test_narration_over_source_rejects_non_positive_source_range(self):
        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=10.0,
            sourceEndTimeSeconds=10.0,
            voiceoverText="Theory line.",
            captionText="Theory line.",
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(scene)


    def test_narration_beat_captions_follow_explicit_pause_timeline(self):
        sample_rate = 24000

        with tempfile.TemporaryDirectory() as temp_dir:
            work_dir = Path(temp_dir)
            first_path = work_dir / "voice-4-beat-1.wav"
            second_path = work_dir / "voice-4-beat-2.wav"

            t = np.arange(int(0.40 * sample_rate), dtype=np.float32) / sample_rate
            tone = (0.2 * np.sin(2.0 * np.pi * 220.0 * t)).astype(np.float32)

            sf.write(str(first_path), tone, sample_rate)
            sf.write(str(second_path), tone, sample_rate)

            scene = CreativeScene(
                order=4,
                type="NARRATION",
                voiceoverText="Plan said leave. Ego said stay.",
                captionText="Plan said leave. Ego said stay.",
                captionStyle="IMPACT",
                narrationBeats=[
                    NarrationBeat(
                        text="Plan said leave.",
                        pauseAfterSeconds=0.50,
                    ),
                    NarrationBeat(
                        text="Ego said stay.",
                        pauseAfterSeconds=0.0,
                    ),
                ],
            )

            cues = main.narration_beat_caption_cues(
                scene,
                work_dir,
                "IMPACT",
            )

        first_beat_end = max(
            cue.end_seconds
            for cue in cues
            if "Plan" in cue.text or "leave" in cue.text
        )
        second_beat_start = min(
            cue.start_seconds
            for cue in cues
            if "Ego" in cue.text or "stay" in cue.text
        )

        self.assertGreaterEqual(
            second_beat_start - first_beat_end,
            0.49,
        )


    def test_narration_beat_model_accepts_explicit_pause(self):
        scene = CreativeScene(
            order=1,
            type="NARRATION",
            voiceoverText="Plan said leave. Ego said stay.",
            captionText="Plan said leave. Ego said stay.",
            narrationBeats=[
                NarrationBeat(
                    text="Plan said leave.",
                    pauseAfterSeconds=0.50,
                ),
                NarrationBeat(
                    text="Ego said stay.",
                    pauseAfterSeconds=0.0,
                ),
            ],
        )

        self.assertEqual(2, len(scene.narrationBeats))
        self.assertEqual(
            0.50,
            scene.narrationBeats[0].pauseAfterSeconds,
        )

    def test_audio_beat_concatenation_inserts_requested_silence(self):
        sample_rate = 1000
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            first_path = temp_path / "first.wav"
            second_path = temp_path / "second.wav"
            output_path = temp_path / "combined.wav"

            sf.write(
                str(first_path),
                np.ones((100, 1), dtype=np.float32) * 0.2,
                sample_rate,
            )
            sf.write(
                str(second_path),
                np.ones((100, 1), dtype=np.float32) * 0.2,
                sample_rate,
            )

            concatenate_audio_with_pauses(
                [first_path, second_path],
                [0.50, 0.0],
                output_path,
            )

            audio, rendered_rate = sf.read(
                str(output_path),
                always_2d=True,
                dtype="float32",
            )

        self.assertEqual(sample_rate, rendered_rate)
        self.assertEqual(700, len(audio))
        self.assertTrue(
            np.allclose(audio[100:600], 0.0, atol=1e-6)
        )

    def test_play_source_rejects_narration_beats(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=1.0,
            sourceEndTimeSeconds=2.0,
            narrationBeats=[
                NarrationBeat(
                    text="Not allowed.",
                    pauseAfterSeconds=0.2,
                )
            ],
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(scene)


    def test_scene_narration_playback_rate_can_override_request_rate(self):
        scene = CreativeScene(
            order=1,
            type="NARRATION",
            voiceoverText="He built one.",
            captionText="HE BUILT ONE.",
            narrationPlaybackRate=1.05,
        )

        self.assertEqual(
            1.05,
            main.scene_narration_playback_rate(scene, 1.15),
        )

    def test_scene_narration_playback_rate_falls_back_to_request_rate(self):
        scene = CreativeScene(
            order=1,
            type="NARRATION",
            voiceoverText="He built one.",
            captionText="HE BUILT ONE.",
        )

        self.assertEqual(
            1.15,
            main.scene_narration_playback_rate(scene, 1.15),
        )


    def test_narration_playback_rate_defaults_to_normal_speed(self):
        request = CreativeRenderRequest(
            scenes=[
                CreativeScene(
                    order=1,
                    type="NARRATION",
                    voiceoverText="Aizen planned this long before anyone noticed.",
                    captionText="Aizen planned this long before anyone noticed.",
                )
            ],
            outputName="narration.mp4",
        )

        self.assertEqual(1.0, request.narrationPlaybackRate)

    def test_generate_voiceover_passes_requested_voice(self):
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "voice.wav"

            def fake_synthesize(_text, raw_path, voice=None):
                raw_path.write_bytes(b"voice-audio")
                self.assertEqual("am_michael", voice)
                return "kokoro"

            with patch.object(
                main,
                "synthesize_speech",
                side_effect=fake_synthesize,
            ) as synthesize_mock:
                main.generate_voiceover(
                    "My boy really queued the one-v-one.",
                    output_path,
                    1.0,
                    "am_michael",
                )

            self.assertTrue(output_path.exists())
            synthesize_mock.assert_called_once()

    def test_creative_render_request_accepts_narration_voice(self):
        request = CreativeRenderRequest(
            scenes=[
                CreativeScene(
                    order=1,
                    type="NARRATION",
                    voiceoverText="Roast line.",
                    captionText="Roast line.",
                    visual=CreativeVisual(
                        type="IMAGE",
                        source="images/test.png",
                        framing="COVER_CROP",
                        motion="STATIC",
                    ),
                )
            ],
            outputName="voice-test.mp4",
            narrationVoice="am_michael",
        )

        self.assertEqual("am_michael", request.narrationVoice)


    def test_generate_voiceover_applies_requested_tempo(self):
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "voice.wav"

            def fake_synthesize(_text, raw_path):
                raw_path.write_bytes(b"raw-audio")
                return "test"

            def fake_run(command, _label):
                Path(command[-1]).write_bytes(b"sped-audio")

            with patch.object(main, "synthesize_speech", side_effect=fake_synthesize), \
                    patch.object(main, "run_command", side_effect=fake_run) as run_mock:
                main.generate_voiceover(
                    "This narration should be faster.",
                    output_path,
                    1.5,
                )

            self.assertTrue(output_path.exists())
            command = run_mock.call_args.args[0]
            self.assertIn("atempo=1.5000", command)


    def test_play_source_renders_in_one_video_encode_with_dialogue_ass(self):
        import tempfile

        scene = CreativeScene(
            order=2,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=100.0,
            sourceEndTimeSeconds=107.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="FIT_BLUR",
                motion="STATIC",
            ),
        )
        words = [
            SourceDialogueWord(
                wordIndex=0,
                text="The",
                startTimeSeconds=101.0,
                endTimeSeconds=101.2,
                confidence=0.99,
            ),
            SourceDialogueWord(
                wordIndex=1,
                text="Miracle",
                startTimeSeconds=101.25,
                endTimeSeconds=101.8,
                confidence=0.99,
            ),
        ]

        with tempfile.TemporaryDirectory() as temp_dir, \
                patch.object(main, "write_source_dialogue_ass", return_value=[object()]), \
                patch.object(main, "run_command") as run_mock:
            main.render_play_source_scene(
                Path(temp_dir) / "episode.mkv",
                scene,
                Path(temp_dir) / "scene.mp4",
                Path(temp_dir),
                video_framing_policy="SCENE",
                output_frame_rate="24000/1001",
                aligned_source_dialogue_words=words,
            )

        self.assertEqual(1, run_mock.call_count)
        command = run_mock.call_args.args[0]
        seek_positions = [i for i, item in enumerate(command) if item == "-ss"]
        self.assertEqual(1, len(seek_positions))
        self.assertEqual("97.000000", command[seek_positions[0] + 1])
        self.assertLess(seek_positions[0], command.index("-i"))
        # A second output -ss would discard the decoded lead-in TWICE.
        self.assertNotIn("-ss", command[command.index("-i") + 2:])
        self.assertEqual("7.000000", command[command.index("-t") + 1])
        self.assertIn("-crf", command)
        self.assertIn("18", command)
        self.assertIn("-filter_complex", command)
        filter_graph = command[command.index("-filter_complex") + 1]
        self.assertIn("boxblur", filter_graph)
        self.assertIn("trim=start=3.000000:duration=7.000000,setpts=PTS-STARTPTS", filter_graph)
        self.assertIn("ass=filename=", filter_graph)
        self.assertLess(
            filter_graph.index("trim=start=3.000000:duration=7.000000"),
            filter_graph.index("ass=filename="),
        )
        self.assertEqual(
            "atrim=start=3.000000:duration=7.000000,asetpts=PTS-STARTPTS",
            command[command.index("-af") + 1],
        )
        # Native source actor audio must remain at its real speed.
        self.assertNotIn("-shortest", command)
        self.assertNotIn("atempo", " ".join(command))
        self.assertNotIn("aresample", " ".join(command))


    def test_narration_over_source_is_one_pass_video_encode(self):
        import tempfile

        scene = CreativeScene(
            order=3,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=200.0,
            sourceEndTimeSeconds=208.0,
            voiceoverText="This attack was exactly what Gerard wanted.",
            captionText="This attack was exactly what Gerard wanted.",
        )

        with tempfile.TemporaryDirectory() as temp_dir, \
                patch.object(main, "generate_voiceover"), \
                patch.object(main, "get_audio_duration", return_value=4.5), \
                patch.object(main, "_write_caption_track", return_value=Path(temp_dir) / "caption.ass"), \
                patch.object(main, "run_command") as run_mock:
            main.render_narration_over_source_scene(
                Path(temp_dir) / "episode.mkv",
                scene,
                Path(temp_dir) / "scene.mp4",
                Path(temp_dir),
                narration_playback_rate=1.5,
            )

        self.assertEqual(1, run_mock.call_count)
        command = run_mock.call_args.args[0]
        self.assertIn("-ss", command)
        self.assertIn("200.0", command)
        self.assertIn("-crf", command)
        self.assertNotIn("-stream_loop", command)
        self.assertIn("1:a:0", command)
        filter_graph = command[command.index("-filter_complex") + 1]
        self.assertIn("ass=filename=", filter_graph)

    def test_procedural_audio_design_assets_are_generated(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bed_path = temp_path / "bed.wav"
            sfx_path = temp_path / "sfx.wav"

            generate_roast_bed(
                1.5,
                bed_path,
            )
            generate_sfx(
                "BASS_HIT",
                sfx_path,
            )

            bed_audio, bed_rate = sf.read(
                str(bed_path),
                always_2d=True,
                dtype="float32",
            )
            sfx_audio, sfx_rate = sf.read(
                str(sfx_path),
                always_2d=True,
                dtype="float32",
            )

        self.assertEqual(48000, bed_rate)
        self.assertEqual(48000, sfx_rate)
        self.assertEqual(2, bed_audio.shape[1])
        self.assertEqual(2, sfx_audio.shape[1])
        self.assertGreater(len(bed_audio), 0)
        self.assertGreater(len(sfx_audio), 0)

    def test_polished_audio_design_assets_are_generated(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            bed_path = temp_path / "bed-v2.wav"

            generate_roast_bed_v2(
                1.5,
                bed_path,
            )

            bed_audio, bed_rate = sf.read(
                str(bed_path),
                always_2d=True,
                dtype="float32",
            )

            generated = []
            for effect_type in (
                "CASH_STING",
                "CLOCK_DOUBLE",
                "IMPACT_DROP",
                "EQUIP_GLINT",
                "VICTORY_TAG",
            ):
                effect_path = temp_path / f"{effect_type}.wav"
                generate_sfx(
                    effect_type,
                    effect_path,
                )
                audio, rate = sf.read(
                    str(effect_path),
                    always_2d=True,
                    dtype="float32",
                )
                generated.append((audio, rate))

        self.assertEqual(48000, bed_rate)
        self.assertEqual(2, bed_audio.shape[1])
        self.assertTrue(all(rate == 48000 for _, rate in generated))
        self.assertTrue(all(audio.shape[1] == 2 for audio, _ in generated))
        self.assertTrue(all(len(audio) > 0 for audio, _ in generated))

    def test_audio_design_asset_resolves_only_inside_media_root(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            media_root = Path(temp_dir)
            asset = media_root / "audio" / "sting.wav"
            asset.parent.mkdir(parents=True, exist_ok=True)
            sf.write(
                str(asset),
                np.zeros((100, 2), dtype=np.float32),
                48000,
            )

            with patch.object(main, "MEDIA_ROOT", media_root):
                resolved = main.resolve_audio_design_asset(
                    "audio/sting.wav"
                )
                self.assertEqual(asset.resolve(), resolved)

                with self.assertRaises(HTTPException):
                    main.resolve_audio_design_asset("../outside.wav")


    def test_final_creative_video_mixes_delayed_audio_overlays(self):
        measurement = {
            "input_i": -16.28,
            "input_tp": -1.17,
            "input_lra": 6.90,
            "input_thresh": -26.91,
            "target_offset": 0.02,
        }
        with (
            patch.object(
                main,
                "measure_creative_mastering_inputs",
                return_value=measurement,
            ) as measure_mock,
            patch.object(main, "run_command") as run_mock,
        ):
            finalize_creative_video(
                Path("concat.txt"),
                Path("final.mp4"),
                [
                    (Path("bed.wav"), 0.0, 0.08),
                    (Path("hit.wav"), 2.5, 0.30),
                ],
            )

        measure_mock.assert_called_once()
        command = run_mock.call_args.args[0]
        command_text = " ".join(str(part) for part in command)

        self.assertIn("-filter_complex", command)
        self.assertIn("adelay=0:all=1", command_text)
        self.assertIn("adelay=2500:all=1", command_text)
        self.assertIn("amix=inputs=3", command_text)
        self.assertIn("loudnorm=I=-14.0", command_text)
        self.assertIn("measured_I=-16.280", command_text)
        self.assertIn("measured_TP=-1.170", command_text)
        self.assertIn("offset=0.020", command_text)
        self.assertIn("linear=false", command_text)
        self.assertEqual("copy", command[command.index("-c:v") + 1])
        self.assertNotIn("-af", command)
        # The mixed audio-design branch must receive exactly the same
        # source95-validated final 48kHz sample clock as the ordinary path.
        self.assertIn(
            "aresample=48000:async=0,asetpts=N/SR/TB[master]",
            command_text,
        )
        self.assertNotIn("atempo", command_text)
        self.assertNotIn("-shortest", command)
        self.assertNotIn("atrim", command_text)


    def test_creative_audio_handoff_locates_scene_concat_master_packet_outliers(self):
        from types import SimpleNamespace
        import json

        probe = {
            "streams": [{"codec_name": "aac", "sample_rate": "48000"}],
            "packets": [
                {"pts_time": "0.000000", "duration_time": "0.021333"},
                {"pts_time": "0.021333", "duration_time": "0.070333"},
                {"pts_time": "0.091666", "duration_time": "0.021334"},
            ],
        }
        with patch.object(
            main,
            "run_command",
            return_value=SimpleNamespace(stdout=json.dumps(probe), stderr=""),
        ) as mocked:
            result = main._probe_creative_audio_handoff_stage(
                Path("creative-concat.txt"), concat_input=True,
            )
        command = mocked.call_args.args[0]
        self.assertEqual("ffprobe", command[0])
        self.assertLess(command.index("-f"), command.index("-show_packets"))
        self.assertEqual("concat", command[command.index("-f") + 1])
        self.assertEqual(48000, result["sampleRate"])
        self.assertEqual(3, result["packetCount"])
        self.assertEqual(1, result["outlierCount"])
        self.assertEqual(1, result["largestDurationOutliers"][0]["index"])
        self.assertAlmostEqual(
            0.049,
            result["outlierExcessTotalSeconds"],
            places=5,
        )
        self.assertAlmostEqual(
            0.113,
            result["lastPacketEndSeconds"],
            places=5,
        )

    def test_creative_audio_handoff_rejects_unreadable_packet_metadata(self):
        from types import SimpleNamespace
        import json

        with patch.object(main, "run_command", return_value=SimpleNamespace(
            stdout=json.dumps({
                "streams": [{"codec_name": "aac", "sample_rate": "48000"}],
                "packets": [{"pts_time": "0", "duration_time": None}],
            }),
            stderr="",
        )):
            with self.assertRaises(HTTPException):
                main._probe_creative_audio_handoff_stage(Path("scene.mp4"))

    def test_creative_audio_handoff_opt_in_is_off_by_default(self):
        request = CreativeRenderRequest(
            sourceUrl="local-media:episode.mp4",
            scenes=[
                CreativeScene(
                    order=1, type="PLAY_SOURCE",
                    sourceStartTimeSeconds=2.0,
                    sourceEndTimeSeconds=3.0,
                ),
            ],
            outputName="source-test.mp4",
        )
        self.assertFalse(request.diagnoseAudioHandoff)

    def test_final_creative_video_preserves_video_and_uses_measured_master(self):
        measurement = {
            "input_i": -16.28,
            "input_tp": -1.17,
            "input_lra": 6.90,
            "input_thresh": -26.91,
            "target_offset": 0.02,
        }
        with (
            patch.object(
                main,
                "measure_creative_mastering_inputs",
                return_value=measurement,
            ) as measure_mock,
            patch.object(main, "run_command") as run_mock,
        ):
            finalize_creative_video(
                Path("concat.txt"),
                Path("final.mp4"),
            )

        measure_mock.assert_called_once_with(
            Path("concat.txt"),
            [],
        )
        command = run_mock.call_args.args[0]
        self.assertEqual("concat", command[command.index("-f") + 1])
        self.assertEqual("copy", command[command.index("-c:v") + 1])
        self.assertNotIn("libx264", command)
        audio_filter = command[command.index("-af") + 1]
        self.assertIn("loudnorm=I=-14.0", audio_filter)
        self.assertIn("TP=-2.0", audio_filter)
        self.assertIn("LRA=11.0", audio_filter)
        self.assertIn("measured_I=-16.280", audio_filter)
        self.assertIn("measured_TP=-1.170", audio_filter)
        self.assertIn("measured_LRA=6.900", audio_filter)
        self.assertIn("measured_thresh=-26.910", audio_filter)
        self.assertIn("offset=0.020", audio_filter)
        self.assertIn("linear=false", audio_filter)
        self.assertTrue(
            audio_filter.endswith(",aresample=48000:async=0,asetpts=N/SR/TB")
        )
        self.assertNotIn("atempo", " ".join(command))
        self.assertNotIn("-shortest", command)
        self.assertNotIn("atrim", audio_filter)
        self.assertEqual("copy", command[command.index("-c:v") + 1])
        self.assertIn("192k", command)

    def test_final_master_sample_clock_is_production_default_for_all_scenes(self):
        """No opt-in flag or 4-scene ceiling applies to production mastering."""
        request = CreativeRenderRequest(
            sourceUrl="local-media:episode.mp4",
            scenes=[
                CreativeScene(
                    order=i, type="PLAY_SOURCE",
                    sourceStartTimeSeconds=i * 10.0,
                    sourceEndTimeSeconds=i * 10.0 + 1.0,
                ) for i in range(15)
            ],
            outputName="production-15-scenes.mp4",
        )
        self.assertFalse(request.diagnoseAudioHandoff)
        self.assertNotIn(
            "experimentFinalMasterSampleClock",
            type(request).model_fields,
        )

    def test_final_master_clock_filter_does_not_change_mastering_measurement(self):
        measurement = {
            "input_i": -16.28, "input_tp": -1.17, "input_lra": 6.90,
            "input_thresh": -26.91, "target_offset": 0.02,
        }
        with (
            patch.object(
                main, "measure_creative_mastering_inputs",
                return_value=measurement,
            ) as measured,
            patch.object(main, "run_command") as run_mock,
        ):
            finalize_creative_video(Path("concat.txt"), Path("final.mp4"))
        measured.assert_called_once_with(Path("concat.txt"), [])
        command = run_mock.call_args.args[0]
        audio_filter = command[command.index("-af") + 1]
        self.assertIn("measured_I=-16.280", audio_filter)
        self.assertIn("linear=false", audio_filter)
        self.assertTrue(audio_filter.endswith(
            ",aresample=48000:async=0,asetpts=N/SR/TB"
        ))
        self.assertNotIn("-t", command)
        self.assertNotIn("-shortest", command)

    def test_loudnorm_true_peak_reserves_codec_headroom(self):
        with (
            patch.object(main, "CREATIVE_MASTER_TRUE_PEAK_DBTP", -1.5),
            patch.object(main, "CREATIVE_MASTER_CODEC_HEADROOM_DB", 0.5),
        ):
            self.assertEqual(
                -2.0,
                main._creative_loudnorm_true_peak_target(),
            )
            self.assertIn(
                "TP=-2.0",
                main._creative_loudnorm_measure_filter(),
            )

    def test_loudnorm_first_pass_json_builds_second_pass_filter(self):
        stderr = """
[Parsed_loudnorm_0 @ 000000] {
    "input_i" : "-16.28",
    "input_tp" : "-1.17",
    "input_lra" : "6.90",
    "input_thresh" : "-26.91",
    "output_i" : "-13.98",
    "output_tp" : "-1.50",
    "output_lra" : "5.80",
    "output_thresh" : "-24.61",
    "normalization_type" : "dynamic",
    "target_offset" : "-0.02"
}
"""
        measurement = main._parse_creative_loudnorm_measurement(stderr)
        audio_filter = main._creative_loudnorm_second_pass_filter(measurement)

        self.assertEqual(-16.28, measurement["input_i"])
        self.assertEqual(-1.17, measurement["input_tp"])
        self.assertEqual(6.90, measurement["input_lra"])
        self.assertEqual(-26.91, measurement["input_thresh"])
        self.assertEqual(-0.02, measurement["target_offset"])
        self.assertIn("measured_I=-16.280", audio_filter)
        self.assertIn("measured_TP=-1.170", audio_filter)
        self.assertIn("offset=-0.020", audio_filter)
        self.assertIn("linear=false", audio_filter)

    def test_end_scene_accepts_explicit_freeze_timestamp(self):
        scene = CreativeScene(
            order=1,
            type="END",
            durationSeconds=2.0,
            captionText="Elite planning?",
            freezeTimeSeconds=1099.5,
            visual=CreativeVisual(
                type="VIDEO",
                source="local-media:///episode.mkv",
                framing="PORTRAIT_CENTER",
                motion="STATIC",
            ),
        )

        validate_creative_scene(scene)
        self.assertEqual(1099.5, scene.freezeTimeSeconds)

    def test_long_silent_freeze_is_rejected(self):
        scene = CreativeScene(
            order=1,
            type="FREEZE_FRAME",
            freezeTimeSeconds=24.0,
            durationSeconds=2.0,
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(scene)

    def test_independent_scene_picture_grades_do_not_touch_voice_timings(self):
        visual = CreativeVisual(
            type="VIDEO", framing="SQUARE_CINEMA", motion="STATIC",
            pictureGrade="PREMIUM_SDR_LIGHT",
        )
        scene = CreativeScene(
            order=2, type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=284.5,
            sourceEndTimeSeconds=289.5,
            durationSeconds=5,
            voiceoverText="Kurourushi appeared again.",
            captionText="Kurourushi appeared again.",
            visual=visual,
        )
        validate_creative_scene(scene)
        self.assertEqual(
            "PREMIUM_SDR_LIGHT",
            main.scene_picture_grade(scene, "PREMIUM_SDR_MAX_RICH"),
        )
        self.assertEqual(5, scene.durationSeconds)
        self.assertEqual(284.5, scene.sourceStartTimeSeconds)

        inherited = scene.model_copy(
            update={"visual": CreativeVisual(type="VIDEO", framing="FIT_BLUR")}
        )
        self.assertEqual(
            "PREMIUM_SDR_MAX_RICH",
            main.scene_picture_grade(inherited, "PREMIUM_SDR_MAX_RICH"),
        )
        invalid = scene.model_copy(
            update={"visual": CreativeVisual(
                type="VIDEO", framing="FIT_BLUR",
                pictureGrade="NONEXISTENT_PRESET",
            )}
        )
        with self.assertRaises(HTTPException):
            validate_creative_scene(invalid)

    def test_render_creative_releases_tts_resources_when_render_fails(self):
        import tempfile

        request = CreativeRenderRequest(
            scenes=[
                CreativeScene(
                    order=1,
                    type="NARRATION",
                    voiceoverText="This render intentionally fails.",
                    captionText="This render intentionally fails.",
                    visual=CreativeVisual(
                        type="IMAGE",
                        source="images/test.png",
                        framing="COVER_CROP",
                        motion="STATIC",
                    ),
                )
            ],
            outputName="cleanup-failure.mp4",
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            work_dir = Path(temp_dir) / "creative-test"
            work_dir.mkdir()

            with patch.object(main.tempfile, "mkdtemp", return_value=str(work_dir)), \
                    patch.object(
                        main,
                        "render_narration_scene",
                        side_effect=RuntimeError("intentional render failure"),
                    ), \
                    patch.object(main, "release_tts_resources") as release_mock:
                with self.assertRaisesRegex(RuntimeError, "intentional render failure"):
                    main.render_creative(request)

            release_mock.assert_called_once_with()
            self.assertFalse(work_dir.exists())


    def test_amv_v2_neon_grade_uses_bounded_bloom_before_caption(self):
        graph, output_label = main._picture_grade_source_prefix(
            "AMV_V2_NEON_CRISP"
        )
        self.assertEqual(output_label, "[graded_source]")
        self.assertIn("unsharp=5:5:0.32", graph)
        self.assertIn("gblur=sigma=3.0", graph)
        self.assertIn("blend=all_mode=screen:all_opacity=0.095", graph)
        self.assertIn("format=yuv420p[graded_source];", graph)
        legacy_graph, legacy_label = main._picture_grade_source_prefix(
            "PREMIUM_SDR_BOLD"
        )
        self.assertNotIn("amv_v2_", legacy_graph)
        self.assertEqual(legacy_label, "[graded_source]")

    def test_named_amv_v2_matches_uploaded_r6_montserrat_and_v1_picture(self):
        scenes = [CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=0, sourceEndTimeSeconds=2,
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP", motion="STATIC",
            ),
        )]
        manifest = {
            "outputName": "owner-r6-style.mp4",
            "scenes": scenes,
            "renderProfile": "NATIVE_SQUARE_1080_CAS018",
            "videoFramingPolicy": "SCENE",
            "pictureGrade": "PREMIUM_SDR_BOLD",
            "amvStyle": "AMV_V2",
        }
        request = CreativeRenderRequest(**manifest)
        self.assertEqual("AMV_V2", request.amvStyle)
        self.assertEqual("PREMIUM_SDR_BOLD", request.pictureGrade)
        self.assertEqual("NATIVE_SQUARE_1080_CAS018", request.renderProfile)
        self.assertEqual(
            "AMV_V2_KINETIC_CENTER", request.sourceDialogueCaptionPreset,
        )
        explicit = CreativeRenderRequest(
            **{**manifest, "sourceDialogueCaptionPreset": "AMV_V2_KINETIC_CENTER"}
        )
        self.assertEqual(
            "AMV_V2_KINETIC_CENTER", explicit.sourceDialogueCaptionPreset
        )

        # Historical Fredoka experiments remain renderable but MUST NOT be
        # mistaken for the owner-approved, named AMV V2 production contract.
        old_experiment = CreativeRenderRequest(
            **{
                **{k: v for k, v in manifest.items() if k != "amvStyle"},
                "sourceDialogueCaptionPreset": "AMV_V2_FREDOKA_GLOW",
            }
        )
        self.assertEqual("DEFAULT", old_experiment.amvStyle)
        self.assertEqual(
            "AMV_V2_FREDOKA_GLOW", old_experiment.sourceDialogueCaptionPreset
        )
        for illegal_preset in ("AMV_V2_FREDOKA_GLOW",):
            with self.assertRaisesRegex(ValueError, "not an unrelated"):
                CreativeRenderRequest(
                    **{**manifest, "sourceDialogueCaptionPreset": illegal_preset}
                )
        with self.assertRaisesRegex(ValueError, "AMV V1 pictureGrade"):
            CreativeRenderRequest(
                **{**manifest, "pictureGrade": "AMV_V2_NEON_CRISP"}
            )
        with self.assertRaisesRegex(ValueError, "NATIVE_SQUARE_1080_CAS018"):
            CreativeRenderRequest(
                **{**manifest, "renderProfile": "STANDARD_1080"}
            )
        with self.assertRaisesRegex(ValueError, "full-bleed"):
            CreativeRenderRequest(
                **{**manifest, "videoFramingPolicy": "FIT_BLUR"}
            )
        overridden = [scenes[0].model_copy(update={
            "visual": CreativeVisual(
                type="VIDEO", framing="COVER_CROP",
                pictureGrade="PREMIUM_SDR_LIGHT",
            ),
        })]
        with self.assertRaisesRegex(ValueError, "global SDR BOLD"):
            CreativeRenderRequest(**{**manifest, "scenes": overridden})

    def test_amv_v2_caption_preset_is_explicit_opt_in(self):
        default = CreativeRenderRequest(
            outputName="amv-default.mp4",
            scenes=[CreativeScene(
                order=0, type="PLAY_SOURCE",
                sourceStartTimeSeconds=0, sourceEndTimeSeconds=2,
            )],
        )
        self.assertEqual(default.sourceDialogueCaptionPreset, "DEFAULT")
        approved = default.model_copy(update={
            "sourceDialogueCaptionPreset": "AMV_V2_KINETIC_CENTER",
        })
        self.assertEqual(
            approved.sourceDialogueCaptionPreset, "AMV_V2_KINETIC_CENTER"
        )
        with self.assertRaises(ValueError):
            CreativeRenderRequest(
                outputName="amv-typo.mp4",
                sourceDialogueCaptionPreset="AMV_V3_UNKNOWN",
                scenes=[CreativeScene(
                    order=0, type="PLAY_SOURCE",
                    sourceStartTimeSeconds=0, sourceEndTimeSeconds=2,
                )],
            )


if __name__ == "__main__":
    unittest.main()
