import sys
import tempfile
import unittest

import numpy as np
import soundfile as sf
from pathlib import Path

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from app.caption_renderer import (  # noqa: E402
    CAPTION_MAX_WIDTH,
    _CAPTION_STYLES,
    _resolved_caption_font_size,
    _wrap_caption_lines,
    build_caption_cues,
    build_speech_aware_caption_cues,
    measure_text_width,
    split_caption_phrases,
    write_caption_ass,
    write_caption_ass_cues,
    write_source_dialogue_ass,
    stabilize_caption_cues,
    CaptionCue,
)


class CaptionRendererTest(unittest.TestCase):
    def test_phrase_chunks_stay_small_and_inside_safe_width(self):
        phrases = split_caption_phrases(
            "Over time that iron reacted with oxygen and oxidized basically it rusted"
        )
        self.assertGreater(len(phrases), 1)
        self.assertTrue(all(len(phrase.split()) <= 3 for phrase in phrases))
        self.assertTrue(
            all(
                measure_text_width(phrase.upper(), 72) <= CAPTION_MAX_WIDTH
                for phrase in phrases
            )
        )

    def test_timed_cues_cover_full_duration(self):
        cues = build_caption_cues(
            "Diablo knew Shion was struggling against Razul.",
            duration_seconds=4.2,
            phrase_timing=True,
        )
        self.assertEqual(0.0, cues[0].start_seconds)
        self.assertAlmostEqual(4.2, cues[-1].end_seconds, places=6)
        for previous, current in zip(cues, cues[1:]):
            self.assertAlmostEqual(previous.end_seconds, current.start_seconds, places=6)

    def test_static_caption_uses_one_full_duration_cue(self):
        cues = build_caption_cues(
            "A deliberate visual hold",
            duration_seconds=2.5,
            phrase_timing=False,
        )
        self.assertEqual(1, len(cues))
        self.assertEqual(0.0, cues[0].start_seconds)
        self.assertEqual(2.5, cues[0].end_seconds)

    def test_ass_file_contains_safe_margins_and_centered_events(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "captions.ass"
            cues = write_caption_ass(
                caption_text=(
                    "The next mission will carry four astronauts around the Moon."
                ),
                duration_seconds=4.0,
                caption_style="EMPHASIS",
                phrase_timing=True,
                output_path=output_path,
            )
            rendered = output_path.read_text(encoding="utf-8")
            self.assertGreater(len(cues), 1)
            self.assertIn("[Events]", rendered)
            self.assertIn("\\pos(540,1100)", rendered)
            self.assertIn(",140,140,0,1", rendered)


    def test_native_square_creator_caption_is_inside_1080_square(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "creator-square.ass"
            cues = write_caption_ass(
                caption_text="A win is not the same as feeling fulfilled.",
                duration_seconds=3.0,
                caption_style="EMPHASIS",
                phrase_timing=True,
                output_path=path,
                canvas_width=1080,
                canvas_height=1080,
            )
            body = path.read_text(encoding="utf-8")
            self.assertGreater(len(cues), 0)
            self.assertIn("PlayResY: 1080", body)
            self.assertIn(r"\pos(540,826)", body)
            self.assertNotIn(r"\pos(540,1100)", body)

    def test_native_square_dub_caption_uses_lower_safe_area(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "source-square.ass"
            write_source_dialogue_ass(
                [CaptionCue("I'm full now.", 0.75, 1.95)],
                path,
                preserve_timing=True,
                canvas_width=1080,
                canvas_height=1080,
            )
            body = path.read_text(encoding="utf-8")
            self.assertIn("PlayResY: 1080", body)
            self.assertIn(r"\pos(540,960)", body)
            self.assertNotIn(r"\pos(540,1420)", body)

    def test_square_narration_has_smaller_type_and_stays_below_central_action(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            for style, maximum in (
                ("NORMAL", 50),
                ("EMPHASIS", 54),
                ("IMPACT", 58),
                ("QUESTION", 54),
            ):
                output = Path(temp_dir) / f"square-{style}.ass"
                cues = [
                    CaptionCue("THAT SMILE SAYS MORE", 0.0, 1.3),
                    CaptionCue("THAN THE SCOREBOARD EVER COULD", 1.3, 3.0),
                ]
                write_caption_ass_cues(
                    cues,
                    style,
                    output,
                    canvas_width=1080,
                    canvas_height=1080,
                )
                ass = output.read_text(encoding="utf-8")
                self.assertIn(r"\pos(540,826)", ass)
                self.assertIn("PlayResY: 1080", ass)
                self.assertIn(",140,140,0,1", ass)
                primary = next(line for line in ass.splitlines()
                               if line.startswith("Style: Primary,"))
                font_size = int(primary.split(",")[2])
                self.assertLessEqual(font_size, maximum)
                self.assertGreaterEqual(font_size, maximum - 8)
                self.assertLess(font_size, _CAPTION_STYLES[style].font_size)

    def test_square_source_dialogue_is_smaller_than_portrait_and_near_bottom(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cues = [
                CaptionCue("THIS IS WHAT IT'S LIKE TO EAT DESSERT!",
                           0.0, 3.2)
            ]
            square = Path(temp_dir) / "dub-square.ass"
            portrait = Path(temp_dir) / "dub-portrait.ass"
            write_source_dialogue_ass(
                cues, square, preserve_timing=True,
                canvas_width=1080, canvas_height=1080,
            )
            write_source_dialogue_ass(cues, portrait, preserve_timing=True)
            square_text = square.read_text(encoding="utf-8")
            portrait_text = portrait.read_text(encoding="utf-8")
            self.assertIn(r"\pos(540,960)", square_text)
            self.assertIn(r"\pos(540,1420)", portrait_text)
            self.assertIn("Style: SourceDialogue,DejaVu Sans,42,", square_text)
            self.assertIn("Style: SourceDialogue,DejaVu Sans,54,", portrait_text)
            self.assertEqual(
                len([line for line in square_text.splitlines()
                     if line.startswith("Dialogue: 0,")]), 1
            )
            self.assertEqual(
                len([line for line in portrait_text.splitlines()
                     if line.startswith("Dialogue: 0,")]), 1
            )

    def test_caption_canvas_rejects_arbitrary_intermediate_crop_geometry(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaises(ValueError):
                write_caption_ass(
                    caption_text="Don't silently crop 9:16 captions",
                    duration_seconds=2.0,
                    caption_style="NORMAL",
                    phrase_timing=False,
                    output_path=Path(temp_dir) / "bad.ass",
                    canvas_width=1080,
                    canvas_height=1440,
                )

    def test_4k_caption_canvas_scales_geometry_and_typography(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "captions-4k.ass"
            write_caption_ass(
                caption_text="Native four K captions",
                duration_seconds=2.0,
                caption_style="EMPHASIS",
                phrase_timing=False,
                output_path=output_path,
                canvas_width=2160,
                canvas_height=3840,
            )
            rendered = output_path.read_text(encoding="utf-8")
            self.assertIn("PlayResX: 2160", rendered)
            self.assertIn("PlayResY: 3840", rendered)
            self.assertIn("\\pos(1080,2200)", rendered)
            self.assertIn(",280,280,0,1", rendered)


    def test_4k_source_dialogue_scales_lower_third_geometry(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "source-dialogue-4k.ass"
            write_source_dialogue_ass(
                [CaptionCue("We are the strongest.", 0.0, 1.5)],
                output_path,
                preserve_timing=True,
                canvas_width=2160,
                canvas_height=3840,
            )
            rendered = output_path.read_text(encoding="utf-8")
            self.assertIn("PlayResX: 2160", rendered)
            self.assertIn("PlayResY: 3840", rendered)
            self.assertIn("\\pos(1080,2840)", rendered)
            self.assertIn(",220,220,0,1", rendered)


    def test_long_merged_impact_caption_wraps_inside_safe_width(self):
        style = _CAPTION_STYLES["IMPACT"]
        wrapped = _wrap_caption_lines(
            "NAH BE SERIOUS BRO PRE-INSTALLED",
            style.font_size,
            font_path=style.font_path,
        )

        lines = wrapped.split(r"\N")
        self.assertGreater(len(lines), 1)
        self.assertTrue(
            all(
                measure_text_width(
                    line,
                    style.font_size,
                    style.font_path,
                ) <= CAPTION_MAX_WIDTH
                for line in lines
            )
        )


    def test_long_narration_captions_resolve_to_two_line_safe_font(self):
        style = _CAPTION_STYLES["IMPACT"]
        cues = [
            CaptionCue(
                "BRO PRE-INSTALLED THE DEBUFFS",
                0.0,
                1.2,
            )
        ]

        font_size = _resolved_caption_font_size(
            cues,
            "IMPACT",
        )
        wrapped = _wrap_caption_lines(
            cues[0].text,
            font_size,
            font_path=style.font_path,
        )

        self.assertLessEqual(len(wrapped.split(r"\N")), 2)
        self.assertLessEqual(font_size, style.font_size)
        self.assertGreaterEqual(font_size, 68)


    def test_all_generated_caption_styles_use_orange_palette(self):
        for style_name in (
            "NORMAL",
            "EMPHASIS",
            "IMPACT",
            "RECEIPT",
            "QUESTION",
        ):
            self.assertEqual(
                "&H0000A5FF",
                _CAPTION_STYLES[style_name].primary_colour,
            )


    def test_impact_caption_uses_condensed_font_and_orange_treatment(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "impact.ass"
            write_caption_ass(
                caption_text="Manufactured the opening",
                duration_seconds=2.0,
                caption_style="IMPACT",
                phrase_timing=False,
                output_path=output_path,
            )
            rendered = output_path.read_text(encoding="utf-8")
            self.assertIn("DejaVu Sans Condensed", rendered)
            self.assertIn("&H0000A5FF", rendered)
            self.assertIn("88", rendered)

    def test_receipt_caption_uses_standard_orange_treatment(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "receipt.ass"
            write_caption_ass(
                caption_text="Wear him down",
                duration_seconds=2.0,
                caption_style="RECEIPT",
                phrase_timing=False,
                output_path=output_path,
            )
            rendered = output_path.read_text(encoding="utf-8")
            self.assertIn("DejaVu Sans Condensed", rendered)
            self.assertIn("&H0000A5FF", rendered)
            self.assertIn("80", rendered)


    def test_short_caption_cues_are_merged_for_readability(self):
        cues = stabilize_caption_cues(
            [
                CaptionCue("HE", 0.00, 0.18),
                CaptionCue("BUILT", 0.20, 0.44),
                CaptionCue("ONE", 0.46, 1.10),
            ],
            duration_seconds=1.10,
            caption_style="IMPACT",
        )

        self.assertLess(len(cues), 3)
        self.assertEqual(0.0, cues[0].start_seconds)
        self.assertGreaterEqual(
            cues[0].end_seconds - cues[0].start_seconds,
            0.85,
        )

    def test_isolated_short_caption_gets_minimum_readable_hold(self):
        cues = stabilize_caption_cues(
            [CaptionCue("NOPE", 0.0, 0.20)],
            duration_seconds=1.2,
            caption_style="IMPACT",
        )

        self.assertEqual(1, len(cues))
        self.assertGreaterEqual(
            cues[0].end_seconds - cues[0].start_seconds,
            0.85,
        )


    def test_precomputed_caption_cues_preserve_exact_gap(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "exact-cues.ass"
            cues = [
                CaptionCue(
                    text="PLAN SAID LEAVE.",
                    start_seconds=0.0,
                    end_seconds=0.50,
                ),
                CaptionCue(
                    text="EGO SAID STAY.",
                    start_seconds=1.0,
                    end_seconds=1.55,
                ),
            ]

            written = write_caption_ass_cues(
                cues,
                "IMPACT",
                output_path,
            )
            rendered = output_path.read_text(encoding="utf-8")

        self.assertEqual(cues, written)
        self.assertIn("0:00:00.00,0:00:00.50", rendered)
        self.assertIn("0:00:01.00,0:00:01.55", rendered)


    def test_source_dialogue_captions_use_lower_third_phrase_style(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "source-dialogue.ass"
            cues = write_source_dialogue_ass(
                [
                    CaptionCue(
                        text="I never said it was a constant release type.",
                        start_seconds=0.5,
                        end_seconds=3.5,
                    )
                ],
                output_path,
            )
            rendered = output_path.read_text(encoding="utf-8")
            self.assertGreater(len(cues), 1)
            self.assertIn("SourceDialogue", rendered)
            self.assertIn("\\pos(540,1420)", rendered)
            self.assertTrue(all(len(cue.text.split()) <= 4 for cue in cues))


    def test_source_dialogue_preserves_whisperx_phrase_timing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "aligned-source-dialogue.ass"
            cues = write_source_dialogue_ass(
                [
                    CaptionCue(
                        text="I never said it",
                        start_seconds=1.125,
                        end_seconds=2.875,
                    )
                ],
                output_path,
                preserve_timing=True,
            )
            self.assertEqual(1, len(cues))
            self.assertAlmostEqual(1.125, cues[0].start_seconds, places=6)
            self.assertAlmostEqual(2.875, cues[0].end_seconds, places=6)
            self.assertEqual("I never said it", cues[0].text)

    def test_wide_hyphenated_creator_token_wraps_without_ellipsis(self):
        style = _CAPTION_STYLES["EMPHASIS"]
        wrapped = _wrap_caption_lines(
            "IMMEDIATE-ATTACKER",
            style.font_size,
            font_path=style.font_path,
        )

        lines = wrapped.split(r"\N")
        self.assertEqual(["IMMEDIATE-", "ATTACKER"], lines)
        self.assertNotIn("…", wrapped)
        self.assertTrue(
            all(
                measure_text_width(
                    line,
                    style.font_size,
                    style.font_path,
                ) <= CAPTION_MAX_WIDTH
                for line in lines
            )
        )

    def test_source_dialogue_long_single_token_is_visually_truncated_to_safe_width(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "long-token.ass"
            write_source_dialogue_ass(
                [
                    CaptionCue(
                        text="Ha-ha-ha-ha-ha-ha-ha-ha-ha-ha-ha-ha-ha-ha-send-be.",
                        start_seconds=0.0,
                        end_seconds=3.0,
                    )
                ],
                output_path,
                preserve_timing=True,
            )
            rendered = output_path.read_text(encoding="utf-8")
            self.assertIn("…", rendered)
            self.assertNotIn(
                "HA-HA-HA-HA-HA-HA-HA-HA-HA-HA-HA-HA-HA-HA-SEND-BE.",
                rendered,
            )

    def test_speech_aware_cues_skip_real_audio_pause(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio_path = Path(temp_dir) / "voice.wav"
            sample_rate = 24000
            t = np.arange(int(0.8 * sample_rate), dtype=np.float32) / sample_rate
            speech = (0.25 * np.sin(2.0 * np.pi * 220.0 * t)).astype(np.float32)
            silence = np.zeros(int(0.7 * sample_rate), dtype=np.float32)
            audio = np.concatenate([speech, silence, speech])
            sf.write(str(audio_path), audio, sample_rate)

            cues = build_speech_aware_caption_cues(
                "Zaraki finally calls Nozarashi and everyone realizes the truth.",
                duration_seconds=len(audio) / sample_rate,
                caption_style="NORMAL",
                timing_audio_path=audio_path,
            )

            self.assertGreater(len(cues), 2)
            # At least one phrase boundary should jump across the 0.7s silent gap
            # instead of allocating caption progress uniformly through it.
            gaps = [
                current.start_seconds - previous.end_seconds
                for previous, current in zip(cues, cues[1:])
            ]
            self.assertTrue(any(gap > 0.35 for gap in gaps))
            self.assertGreaterEqual(cues[0].start_seconds, 0.0)
            self.assertLessEqual(cues[-1].end_seconds, len(audio) / sample_rate)


    def test_amv_v2_kinetic_square_preserves_actor_clock_and_animation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "amv-v2-dub.ass"
            original = CaptionCue("Throughout Heaven", 1.125, 2.875)
            cues = write_source_dialogue_ass(
                [original], output, preserve_timing=True,
                canvas_width=1080, canvas_height=1080,
                style_preset="AMV_V2_KINETIC_CENTER",
            )
            self.assertEqual(cues, [original])
            ass = output.read_text(encoding="utf-8")
            self.assertIn("Style: SourceDialogue,Montserrat ExtraBold,40,", ass)
            self.assertIn(r"\pos(540,562)", ass)
            self.assertIn(r"\fscx95\fscy95", ass)
            self.assertIn(r"\t(0,1750,\fscx106\fscy106)", ass)
            self.assertIn(r"\fad(110,110)", ass)
            self.assertIn(r"\blur0.55", ass)
            self.assertIn("0:00:01.12,0:00:02.88,SourceDialogue", ass)

    def test_amv_v2_font_is_real_montserrat_and_not_a_silent_fallback(self):
        from app.caption_renderer import (
            AMV_V2_MONT_FONT_PATH, AMV_V2_MONT_FONT_NAME,
            _require_amv_v2_montserrat,
        )
        self.assertEqual(AMV_V2_MONT_FONT_NAME, "Montserrat ExtraBold")
        self.assertEqual(AMV_V2_MONT_FONT_PATH.name, "Montserrat-ExtraBold.otf")
        _require_amv_v2_montserrat()

    def test_amv_v2_rejects_non_square_and_invalid_preset(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "amv-invalid.ass"
            cue = CaptionCue("HELLO", 0.0, 0.8)
            with self.assertRaisesRegex(ValueError, "require 1080x1080"):
                write_source_dialogue_ass(
                    [cue], output, style_preset="AMV_V2_KINETIC_CENTER",
                )
            with self.assertRaisesRegex(ValueError, "Unsupported"):
                write_source_dialogue_ass(
                    [cue], output, canvas_width=1080, canvas_height=1080,
                    style_preset="AN_UNKNOWN_STYLE",
                )


    def test_amv_v2_fredoka_has_authentic_bold_face_and_layered_entrance(self):
        from app.caption_renderer import (
            AMV_V2_FREDOKA_FONT_NAME,
            AMV_V2_FREDOKA_FONT_PATH,
            _require_amv_v2_fredoka,
        )
        self.assertEqual(AMV_V2_FREDOKA_FONT_NAME, "Fredoka")
        self.assertEqual(AMV_V2_FREDOKA_FONT_PATH.name, "Fredoka-Bold.ttf")
        _require_amv_v2_fredoka()

        with tempfile.TemporaryDirectory() as temp_dir:
            out = Path(temp_dir) / "fredoka-glow.ass"
            source = CaptionCue("Unleashed Pure", 1.125, 2.875)
            cues = write_source_dialogue_ass(
                [source], out, preserve_timing=True,
                canvas_width=1080, canvas_height=1080,
                style_preset="AMV_V2_FREDOKA_GLOW",
            )
            self.assertEqual([source], cues)
            ass = out.read_text(encoding="utf-8")
            self.assertIn("Style: SourceDialogue,Fredoka,44,", ass)
            self.assertIn("&H00F3F9FF", ass)
            self.assertEqual(3, ass.count("SourceDialogue,,0,0,0,,"))
            for layer in ("Dialogue: 0,", "Dialogue: 1,", "Dialogue: 2,"):
                self.assertIn(layer + "0:00:01.12,0:00:02.88,", ass)
            self.assertIn(r"\pos(540,562)", ass)
            self.assertIn(r"\pos(540,567)", ass)
            self.assertIn(r"\blur4.0", ass)
            self.assertIn(r"\bord4", ass)
            self.assertIn(r"\bord2.0", ass)
            self.assertIn(r"\blur4.2", ass)
            self.assertIn(r"\t(0,180,\3a&HFF&)", ass)
            self.assertIn(r"\t(0,1750,\fscx105\fscy105)", ass)
            self.assertNotIn("Montserrat ExtraBold", ass)

    def test_amv_v2_larger_fredoka_long_phrase_stays_within_square_safe_area(self):
        from app.caption_renderer import AMV_V2_FREDOKA_FONT_PATH, measure_text_width

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "larger-fredoka.ass"
            original = CaptionCue(
                "Throughout heaven and earth I alone am the honored one",
                1.125, 3.875,
            )
            cues = write_source_dialogue_ass(
                [original], path, preserve_timing=True,
                canvas_width=1080, canvas_height=1080,
                style_preset="AMV_V2_FREDOKA_GLOW",
            )
            self.assertEqual([original], cues)
            ass = path.read_text(encoding="utf-8")
            self.assertIn("SourceDialogue,Fredoka,44,", ass)
            main = next(line for line in ass.splitlines()
                        if line.startswith("Dialogue: 2,"))
            self.assertIn("0:00:01.12,0:00:03.88,SourceDialogue", main)
            display_text = main.split("}", 1)[1]
            lines = display_text.split(r"\N")
            self.assertGreater(len(lines), 1)
            self.assertLessEqual(len(lines), 3)
            self.assertNotIn("…", display_text)
            for text_line in lines:
                pixel_width = measure_text_width(
                    text_line, 44, AMV_V2_FREDOKA_FONT_PATH
                )
                self.assertLessEqual(pixel_width, 690)
                # Includes 105% zoom, letterspacing, shadow and glow padding;
                # the visible line remains within a centered 900px-safe region.
                self.assertLess(pixel_width * 1.05 + len(text_line) + 32, 900)
            self.assertEqual(
                3, ass.count("0:00:01.12,0:00:03.88,SourceDialogue")
            )

    def test_amv_v2_fredoka_non_square_rejected_before_font_access(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaisesRegex(ValueError, "require 1080x1080"):
                write_source_dialogue_ass(
                    [CaptionCue("TEST", 0, 1)],
                    Path(temp_dir) / "out.ass",
                    style_preset="AMV_V2_FREDOKA_GLOW",
                )


if __name__ == "__main__":
    unittest.main()
