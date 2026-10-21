"""Deterministic isolated anime-meme rendering and immutable local-output tests."""
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import ValidationError

from app.meme_short_renderer import MemeRenderRequest, render_meme_short, write_meme_ass


SOURCE = (
    "local-media:///%5BYameii%5D%20Jujutsu%20Kaisen%20-%20S02E17"
    "%20%5BEnglish%20Dub%5D%20%5BFUNi%20WEB-DL%201080p%5D"
    "%20%5B0F520D05%5D.mkv"
)


def sample_request(**overrides):
    data = {
        "formatType": "ANIME_MEME",
        "sourceUrl": SOURCE,
        "outputName": "meme-jjk-mahoraga-cashier-r1.mp4",
        "renderProfile": "NATIVE_SQUARE_1080_CAS018",
        "pictureGrade": "PREMIUM_SDR_BOLD",
        "captionLines": ["Cashier: your card declined", "Megumi:"],
        "captionPosition": "TOP",
        "captionFontSize": 40,
        "brandText": "Anime Moment Lab",
        "clips": [
            {"sourceStartTimeSeconds": 400.0, "sourceEndTimeSeconds": 403.8, "focusX": 0.5},
            {"sourceStartTimeSeconds": 405.0, "sourceEndTimeSeconds": 407.0, "focusX": 0.5},
        ],
    }
    data.update(overrides)
    return MemeRenderRequest.model_validate(data)


class MemeRendererTests(TestCase):
    def test_contract_rejects_untrusted_files_non_square_grade_invalid_text(self):
        for kw in [
            {"sourceUrl": "https://example.com/raw.mp4"},
            {"outputName": "../meme-evil.mp4"},
            {"outputName": "source88-recap.mp4"},
            {"renderProfile": "PORTRAIT"},
            {"pictureGrade": "PREMIUM_SDR_NORMAL"},
            {"captionPosition": "OFFSCREEN"},
            {"captionLines": ["valid", "{\\dangerous}"]},
            {"captionLines": ["X" * 51]},
        ]:
            with self.subTest(kw=kw), self.assertRaises(ValidationError):
                sample_request(**kw)

    def test_center_and_multi_line_caption_and_immutable_brand(self):
        request = sample_request(
            captionLines=[
                "Megumi when the cashier",
                "says 'card declined'",
                "WITH THIS TREASURE...",
            ],
            captionPosition="CENTER",
            captionFontSize=34,
        )
        with self.assertRaises(ValidationError):
            sample_request(brandText="Borrowed Creator Watermark")
        root = Path(tempfile.mkdtemp(prefix="test-meme-subtitles-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        dest = root / "meme.ass"
        write_meme_ass(dest, request, 5.82)
        text = dest.read_text("utf-8")
        self.assertIn("PlayResX: 1080", text)
        self.assertIn("PlayResY: 1080", text)
        self.assertIn("Style: Meme,DejaVu Sans,34", text)
        self.assertIn("1,3.0,2.6,5,", text)  # stronger black shadow preserves centered caption
        self.assertIn("Style: Brand,DejaVu Sans,18", text)
        self.assertIn("&H70DDDDDD", text)  # subdued alpha: not fully opaque caption white
        self.assertIn("&HA5000000,&HFF000000,0,0,0,0", text)  # no bold; very soft outline
        self.assertIn("Megumi when the cashier\\Nsays 'card declined'\\NWITH THIS TREASURE...", text)
        self.assertIn("Dialogue: 0,0:00:00.00,0:00:05.82", text)
        self.assertIn("Dialogue: 1,0:00:00.00,0:00:05.82,Brand", text)
        self.assertIn("Anime Moment Lab", text)

    def test_uses_no_audio_at_any_stage_and_no_external_music(self):
        req = sample_request()
        root = Path(tempfile.mkdtemp(prefix="test-meme-render-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        videos = root / "videos"
        scratch = root / "temp"
        videos.mkdir()
        scratch.mkdir()
        episode = root / "episode.mkv"
        episode.write_bytes(b"test source placeholder")
        commands = []

        def fake_command(args, label):
            commands.append((args, label))
            if args[0] == "ffprobe":
                return SimpleNamespace(stdout="1450.0\n")
            Path(args[-1]).write_bytes(b"test generated artifact")
            return SimpleNamespace(stdout="")

        with patch("app.audio_design.generate_roast_bed_v2") as no_music:
            result = render_meme_short(
                req, resolve_source=lambda _, __: episode,
                run_command=fake_command, work_root=scratch,
                video_root=videos, grade_filter="eq=saturation=1.165",
            )
        no_music.assert_not_called()
        self.assertEqual(result["filePath"], "generated/videos/" + req.outputName)
        self.assertEqual(result["music"], "NONE_ADD_IN_YOUTUBE_SHORTS_SOUND_PICKER")
        self.assertEqual(result["brand"], "Anime Moment Lab")
        self.assertTrue((videos / req.outputName).is_file())
        for command, label in commands:
            if command[0] == "ffmpeg":
                self.assertIn("-an", command, label)
                self.assertNotIn("-c:a", command, label)
        shots = [cmd for cmd, label in commands if "RENDER ANIME MEME SHOT" in label]
        self.assertEqual(len(shots), 2)
        for cmd in shots:
            vf = cmd[cmd.index("-vf") + 1]
            self.assertIn("eq=saturation=1.165", vf)
            self.assertIn("crop=w='min(iw,ih)'", vf)
            self.assertIn("scale=1080:1080", vf)
            self.assertIn("cas=strength=0.18", vf)
        last = next(cmd for cmd, label in commands if label.startswith("FINALIZE SILENT"))
        self.assertIn("ass=", last[last.index("-vf") + 1])

        with self.assertRaises(HTTPException) as err:
            render_meme_short(
                req, resolve_source=lambda _, __: episode,
                run_command=fake_command, work_root=scratch,
                video_root=videos, grade_filter="eq=saturation=1.165",
            )
        self.assertEqual(err.exception.status_code, 409)

    def test_potentialman_bottom_center_image_watermark_and_caption_shadow(self):
        req = sample_request(
            brandText="PotentialMan Editz",
            watermarkImageId="POTENTIALMAN_EDITZ_MEGUMI_MANGA",
            watermarkPosition="BOTTOM_CENTER",
            captionFontSize=32,
        )
        self.assertEqual(req.watermarkImageId, "POTENTIALMAN_EDITZ_MEGUMI_MANGA")
        with self.assertRaises(ValidationError):
            sample_request(watermarkImageId="POTENTIALMAN_EDITZ_MEGUMI_MANGA")
        with self.assertRaises(ValidationError):
            sample_request(brandText="PotentialMan Editz", watermarkImageId="arbitrary-file.png")
        with self.assertRaises(ValidationError):
            sample_request(brandText="PotentialMan Editz", watermarkImageId="POTENTIALMAN_EDITZ_MEGUMI_MANGA", watermarkPosition="TOP_LEFT")
        root = Path(tempfile.mkdtemp(prefix="test-image-watermark-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        ass = root / "meme.ass"
        write_meme_ass(ass, req, 7.6)
        text = ass.read_text("utf-8")
        self.assertIn("1,3.0,2.6,8,", text)  # explicit black caption shadow
        self.assertNotIn("Dialogue: 1,", text)  # no competing text-only brand
        videos, scratch = root / "videos", root / "temp"
        videos.mkdir()
        scratch.mkdir()
        source = root / "episode.mkv"
        source.write_bytes(b"fake episode")
        commands = []

        def fake_command(cmd, description):
            commands.append((cmd, description))
            if cmd[0] == "ffprobe":
                return SimpleNamespace(stdout="1450.0\n")
            Path(cmd[-1]).write_bytes(b"fake mp4")
            return SimpleNamespace(stdout="")

        response = render_meme_short(
            req, resolve_source=lambda url, folder: source,
            run_command=fake_command, work_root=scratch,
            video_root=videos, grade_filter="eq=saturation=1.165",
        )
        self.assertEqual(response["brand"], "PotentialMan Editz")
        self.assertEqual(response["watermarkPosition"], "BOTTOM_CENTER")
        self.assertEqual(response["squareFillMode"], "SOURCE_CROP_FULL_BLEED_NO_BLUR")
        self.assertEqual(response["sourceMatteTopPx"], 0)
        self.assertEqual(response["sourceMatteBottomPx"], 0)
        self.assertEqual(response["music"], "NONE_ADD_IN_YOUTUBE_SHORTS_SOUND_PICKER")
        final = next(cmd for cmd, label in commands if label.startswith("FINALIZE SILENT"))
        self.assertIn("-filter_complex", final)
        graph = final[final.index("-filter_complex") + 1]
        self.assertIn("colorchannelmixer=aa=0.60", graph)
        self.assertIn("overlay=x=(W-w)/2:y=H-h-35", graph)
        self.assertIn("format=yuv420p[v]", graph)
        self.assertIn("-loop", final)
        self.assertIn("-an", final)
        self.assertNotIn("-c:a", final)
        first_shot = next(cmd for cmd, label in commands if label == "RENDER ANIME MEME SHOT 1")
        self.assertIn("crop=w='min(iw,ih)'", first_shot[first_shot.index("-vf") + 1])
        self.assertIn("scale=1080:1080", first_shot[first_shot.index("-vf") + 1])

    def test_meme_amv_narration_uses_shared_square_caption_lane(self):
        from app.caption_renderer import SQUARE_CREATOR_POSITION_Y
        self.assertEqual(SQUARE_CREATOR_POSITION_Y, 826)
        req = sample_request(
            captionPosition="AMV_NARRATION",
            captionFontSize=32,
            brandText="PotentialMan Editz",
            watermarkImageId="POTENTIALMAN_EDITZ_MEGUMI_MANGA",
            sourceMatteTopPx=104,
            sourceMatteBottomPx=104,
        )
        root = Path(tempfile.mkdtemp(prefix="test-meme-amv-caption-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        ass = root / "meme.ass"
        write_meme_ass(ass, req, 7.6)
        subtitle = ass.read_text("utf-8")
        self.assertIn("\\\\an5\\\\pos(540,826)", subtitle)
        self.assertIn("1,3.0,2.6,5,", subtitle)
        self.assertNotIn("Dialogue: 1,", subtitle)
        self.assertTrue(req.sourceMatteTopPx == req.sourceMatteBottomPx == 104)

    def test_embedded_cinema_letterbox_trim_before_real_square_crop(self):
        request = sample_request(
            brandText="PotentialMan Editz",
            watermarkImageId="POTENTIALMAN_EDITZ_MEGUMI_MANGA",
            sourceMatteTopPx=104,
            sourceMatteBottomPx=104,
        )
        with self.assertRaises(ValidationError):
            sample_request(sourceMatteTopPx=160, sourceMatteBottomPx=150)
        root = Path(tempfile.mkdtemp(prefix="test-true-square-no-matte-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        videos, scratch = root / "videos", root / "scratch"
        videos.mkdir()
        scratch.mkdir()
        source = root / "episode.mkv"
        source.write_bytes(b"placeholder")
        commands = []

        def fake_command(cmd, label):
            commands.append((cmd, label))
            if cmd[0] == "ffprobe":
                return SimpleNamespace(stdout="1450\n")
            Path(cmd[-1]).write_bytes(b"placeholder")
            return SimpleNamespace(stdout="")

        result = render_meme_short(
            request, resolve_source=lambda url, folder: source,
            run_command=fake_command, work_root=scratch,
            video_root=videos, grade_filter="eq=saturation=1.165",
        )
        self.assertEqual(result["sourceMatteTopPx"], 104)
        self.assertEqual(result["sourceMatteBottomPx"], 104)
        source_cmd = next(cmd for cmd, name in commands if name == "RENDER ANIME MEME SHOT 1")
        source_filters = source_cmd[source_cmd.index("-vf") + 1]
        self.assertIn("crop=w=iw:h='ih-104-104':x=0:y=104", source_filters)
        self.assertIn("crop=w='min(iw,ih)':h='min(iw,ih)'", source_filters)
        self.assertLess(source_filters.index("h='ih-104-104'"), source_filters.index("w='min(iw,ih)'"))
        self.assertIn("scale=1080:1080", source_filters)
        self.assertNotIn("pad=", source_filters)
        self.assertNotIn("blur=", source_filters)

    def test_source_duration_and_total_limits_fail_closed(self):
        with self.assertRaises(ValidationError):
            sample_request(clips=[
                {"sourceStartTimeSeconds": 30, "sourceEndTimeSeconds": 36},
            ])
        with self.assertRaises(ValidationError):
            sample_request(clips=[
                {"sourceStartTimeSeconds": 1, "sourceEndTimeSeconds": 2},
            ])
