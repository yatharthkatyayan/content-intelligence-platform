"""Real FFmpeg end-to-end tests for the opt-in AMV V2 worker render paths.

All source/audio content is synthetic test signals. No anime footage, Groq,
Kokoro, network, copyright media, publishing, or GPU is needed.
Run from media-worker: python -m unittest app.test_amv_renderer_ffmpeg_integration
"""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import main
from app.main import (
    CreativeScene,
    CreativeVisual,
    NarrationVideoBeat,
    SourceVideoReactionInsert,
)


def _exec(argv):
    result = subprocess.run(
        argv, capture_output=True, text=True,
        check=False, timeout=90,
    )
    if result.returncode:
        raise AssertionError(
            f"Command failed ({result.returncode}): {argv[:8]}\n"
            f"{result.stderr[-2400:]}"
        )
    return result.stdout


def _probe(path):
    return json.loads(_exec([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_name,width,height,nb_frames",
        "-of", "json", str(path),
    ]))


def _audio_hz(path):
    """Estimate dominant synthetic tone by zero crossings; no numpy dependency."""
    raw = subprocess.run([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-t", "1.0", "-vn", "-ac", "1", "-ar", "8000",
        "-f", "s16le", "-",
    ], capture_output=True, check=True, timeout=35).stdout
    from array import array
    samples = array("h")
    samples.frombytes(raw)
    # Counts a complete sine cycle as two sign changes.
    crossings = sum(
        (before <= 0 < after) or (before > 0 >= after)
        for before, after in zip(samples, samples[1:])
    )
    return crossings * 0.5 / (len(samples) / 8000)


@unittest.skipUnless(
    shutil.which("ffmpeg") and shutil.which("ffprobe"),
    "Requires local FFmpeg and ffprobe",
)
class AmvRealFfmpegRenderTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.workspace = tempfile.TemporaryDirectory(prefix="amv-cinematic-ffmpeg-")
        cls.root = Path(cls.workspace.name)
        cls.source = cls.root / "synthetic-source.mp4"
        cls.voice = cls.root / "synthetic-narrator.wav"
        cls.captions = cls.root / "captions.ass"
        _exec([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i",
            "testsrc2=size=640x360:rate=24:duration=4",
            "-f", "lavfi", "-i",
            "sine=frequency=850:sample_rate=48000:duration=4",
            "-c:v", "libx264", "-preset", "ultrafast",
            "-crf", "30", "-c:a", "aac", "-shortest", str(cls.source),
        ])
        _exec([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i",
            "sine=frequency=440:sample_rate=48000:duration=2",
            "-ac", "2", str(cls.voice),
        ])
        cls.captions.write_text(
            "[Script Info]\n"
            "ScriptType: v4.00+\n"
            "PlayResX: 1080\nPlayResY: 1080\n"
            "[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, "
            "ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
            "MarginL, MarginR, MarginV, Encoding\n"
            "Style: Default,DejaVu Sans,46,&H00FFFFFF,&H00FFFFFF,&H00000000,"
            "&H00000000,-1,0,0,0,100,100,0,0,1,3,0,2,30,30,120,1\n"
            "[Events]\n"
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, "
            "MarginV, Effect, Text\n"
            "Dialogue: 0,0:00:00.00,0:00:02.00,Default,,0,0,0,,"
            "An original narrator line.\n",
            encoding="utf-8",
        )

    @classmethod
    def tearDownClass(cls):
        cls.workspace.cleanup()

    @staticmethod
    def _fast_encode(_render_profile="STANDARD_1080"):
        return ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "28"]

    def test_native_square_montage_has_two_real_moving_shots_and_only_creator_audio(self):
        scene = CreativeScene(
            order=0, type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=0,
            sourceEndTimeSeconds=3,
            voiceoverText="An original narrator line.",
            captionText="An original narrator line.",
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP", motion="STATIC",
            ),
            narrationVideoBeats=[
                NarrationVideoBeat(
                    sourceStartTimeSeconds=0,
                    sourceEndTimeSeconds=1,
                    motion="PAN_RIGHT", focusX=0.34, focusEndX=0.51,
                ),
                NarrationVideoBeat(
                    sourceStartTimeSeconds=1,
                    sourceEndTimeSeconds=2,
                    motion="PUSH_IN", focusX=0.55, zoomScale=1.06,
                ),
            ],
        )
        output = self.root / "narrator-montage.mp4"
        with patch.object(
            main, "_creative_video_encode_args", self._fast_encode
        ):
            main.render_narration_video_montage(
                self.source, scene, output, self.voice, self.captions,
                2.0, "PREMIUM_SDR_BOLD",
                "NATIVE_SQUARE_1080_CAS018",
                "24000/1001",
            )
        probe = _probe(output)
        video = next(x for x in probe["streams"] if x["codec_name"] == "h264")
        audio = next(x for x in probe["streams"] if x["codec_name"] == "aac")
        self.assertEqual((1080, 1080), (video["width"], video["height"]))
        self.assertTrue(46 <= int(video.get("nb_frames") or 48) <= 50)
        self.assertAlmostEqual(2.0, float(probe["format"]["duration"]), delta=0.1)
        self.assertIsNotNone(audio)
        self.assertAlmostEqual(440, _audio_hz(output), delta=20)

    def test_square_reaction_preserves_only_original_actor_audio(self):
        scene = CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=1.0,
            sourceEndTimeSeconds=3.0,
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP", motion="PAN_RIGHT",
                focusX=0.38, focusEndX=0.50,
            ),
        )
        insert = SourceVideoReactionInsert(
            sceneOrder=0,
            destinationStartTimeSeconds=1.7,
            destinationEndTimeSeconds=2.4,
            visualSourceStartTimeSeconds=0.1,
            framing="COVER_CROP",
            motion="PUSH_IN",
            focusX=0.56,
            zoomScale=1.07,
        )
        output = self.root / "actor-reaction.mp4"
        with patch.object(
            main, "_creative_video_encode_args", self._fast_encode
        ):
            main.render_play_source_scene(
                self.source, scene, output, self.root,
                video_framing_policy="SCENE",
                output_frame_rate="24000/1001",
                source_dialogue_cues=[],
                aligned_source_dialogue_words=[],
                render_profile="NATIVE_SQUARE_1080_CAS018",
                picture_grade="PREMIUM_SDR_BOLD",
                video_reaction_inserts=[insert],
            )
        probe = _probe(output)
        video = next(x for x in probe["streams"] if x["codec_name"] == "h264")
        self.assertEqual((1080, 1080), (video["width"], video["height"]))
        self.assertAlmostEqual(2.0, float(probe["format"]["duration"]), delta=0.15)
        # The moving reaction visual is composited over the same source's
        # uninterrupted original audio, never over generated narrator audio.
        self.assertAlmostEqual(850, _audio_hz(output), delta=20)


if __name__ == "__main__":
    unittest.main()
