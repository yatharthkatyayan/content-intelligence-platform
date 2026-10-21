"""Safety and FFmpeg-contract unit tests for the opt-in meme renderer."""
from pathlib import Path
import tempfile
import shutil
from types import SimpleNamespace
from unittest.mock import patch

import unittest
from pydantic import ValidationError
from fastapi import HTTPException

from app.meme_short_renderer import MemeRenderRequest, render_meme_short, write_meme_ass


SOURCE = (
    "local-media:///%5BYameii%5D%20Jujutsu%20Kaisen%20-%20S02E01"
    "%20%5BEnglish%20Dub%5D%20%5BCR%20WEB-DL%201080p%5D"
    "%20%5B102AE8C4%5D.mkv"
)


def sample_request(**overrides):
    data = {
        "formatType": "ANIME_MEME",
        "sourceUrl": SOURCE,
        "outputName": "meme-jjk-gojo-review-test-r1.mp4",
        "renderProfile": "NATIVE_SQUARE_1080_CAS018",
        "pictureGrade": "PREMIUM_SDR_BOLD",
        "captionLines": [
            "POV: You save someone's life",
            "and still get a 1-star review",
        ],
        "clips": [
            {"sourceStartTimeSeconds": 741.8, "sourceEndTimeSeconds": 745.7, "focusX": 0.4},
            {"sourceStartTimeSeconds": 757.1, "sourceEndTimeSeconds": 759.02, "focusX": 0.5},
        ],
    }
    data.update(overrides)
    return MemeRenderRequest.model_validate(data)


class MemeRendererTests(unittest.TestCase):
    def test_contract_requires_local_source_and_square_sdr_bold(self):
        with self.assertRaises(ValidationError):
            sample_request(sourceUrl="https://example.com/anime.mp4")
        with self.assertRaises(ValidationError):
            sample_request(renderProfile="STANDARD_1080")
        with self.assertRaises(ValidationError):
            sample_request(pictureGrade="PREMIUM_SDR_VIVID")
        with self.assertRaises(ValidationError):
            sample_request(outputName="../recaps/other.mp4")


    def test_rejects_overlong_joke_and_unbounded_clips():
        with self.assertRaises(ValidationError):
            sample_request(captionLines=["X" * 50])
        with self.assertRaises(ValidationError):
            sample_request(
                clips=[{"sourceStartTimeSeconds": 1, "sourceEndTimeSeconds": 10}]
            )


    def test_persistent_small_caption_does_not_create_title_card(self):
        tmp_path = Path(tempfile.mkdtemp(prefix='test-meme-ass-'))
        self.addCleanup(shutil.rmtree, tmp_path, ignore_errors=True)
        req = sample_request()
        ass = tmp_path / "meme.ass"
        write_meme_ass(ass, req, 5.82)
        text = ass.read_text(encoding="utf-8")
        assert "PlayResX: 1080" in text
        assert "PlayResY: 1080" in text
        assert "DejaVu Sans,46" in text
        assert "POV: You save someone's life\\Nand still get a 1-star review" in text
        assert "Dialogue: 0,0:00:00.00,0:00:05.82" in text


    def test_render_pipeline_uses_source_crop_grade_original_music_and_local_output(self):
        tmp_path = Path(tempfile.mkdtemp(prefix='test-meme-render-'))
        self.addCleanup(shutil.rmtree, tmp_path, ignore_errors=True)
        req = sample_request()
        videos = tmp_path / "videos"
        work = tmp_path / "media"
        videos.mkdir()
        work.mkdir()
        episode = tmp_path / "episode.mkv"
        episode.write_bytes(b"fake local source")
        commands = []

        def fake_command(args, label):
            commands.append((args, label))
            if args[0] == "ffprobe":
                return SimpleNamespace(stdout="1435.086\n")
            Path(args[-1]).write_bytes(b"mock movie")
            return SimpleNamespace(stdout="")

        with patch("app.meme_short_renderer.generate_roast_bed_v2") as bed:
            result = render_meme_short(
                req,
                resolve_source=lambda url, folder: episode,
                run_command=fake_command,
                work_root=work,
                video_root=videos,
                grade_filter="curves=all='0/0 1/1',eq=saturation=1.165",
            )
        assert result["filePath"] == "generated/videos/meme-jjk-gojo-review-test-r1.mp4"
        assert result["renderProfile"] == "NATIVE_SQUARE_1080_CAS018"
        assert result["music"] == "ORIGINAL_PROCEDURAL_BED_V2"
        bed.assert_called_once()
        assert (videos / req.outputName).exists()
        clip_cmds = [cmd for cmd, label in commands if "RENDER ANIME MEME SHOT" in label]
        assert len(clip_cmds) == 2
        for command in clip_cmds:
            assert "-an" in command
            filter_value = command[command.index("-vf") + 1]
            assert "saturation=1.165" in filter_value
            assert "crop=w='min(iw,ih)'" in filter_value
            assert "scale=1080:1080" in filter_value
            assert "cas=strength=0.18" in filter_value
        final = next(cmd for cmd, name in commands if name == "FINALIZE ANIME MEME SQUARE AND AUDIO")
        assert "loudnorm=I=-14:TP=-2:LRA=7" in final[final.index("-filter_complex") + 1]
        assert any("ass=" in x for x in final)

        # Immutable review-master policy: no overwrite of an already rendered filename.
        with self.assertRaises(HTTPException) as err:
            render_meme_short(
                req,
                resolve_source=lambda url, folder: episode,
                run_command=fake_command,
                work_root=work, video_root=videos,
                grade_filter="eq=saturation=1.165",
            )
        assert err.value.status_code == 409
