"""Bounded reusable covered transition between real source-verified camera flights."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from unittest import mock

import pytest

from app import multiplane_world_transition as world


def test_rejects_untrusted_clip_paths_and_fade_bounds(tmp_path: Path):
    ok = {
        "filmId": "film-two-world-demo-a1",
        "clips": [{"flightId": "flight-ruins-a1", "startFrame": 0, "frameCount": 16},
                  {"flightId": "flight-forest-a1", "startFrame": 0, "frameCount": 16}],
        "fadeFrames": 3,
    }
    bad = [
        {**ok, "filmId": "film-../escape"},
        {**ok, "fadeFrames": 0},
        {**ok, "fadeFrames": "3"},
        {**ok, "clips": []},
        {**ok, "clips": [ok["clips"][0], ok["clips"][0]]},
        {**ok, "clips": [{**ok["clips"][0], "path": "C:/absolute.mp4"},
                         ok["clips"][1]]},
        {**ok, "clips": [{**ok["clips"][0], "startFrame": True},
                         ok["clips"][1]]},
        {**ok, "clips": [{**ok["clips"][0], "frameCount": 2},
                         ok["clips"][1]]},
    ]
    for value in bad:
        with pytest.raises(ValueError):
            world._inputs(tmp_path, value)


@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
                    reason="Real FFmpeg/ffprobe required")
def test_real_covered_cut_join_with_immutable_flight_shas(tmp_path: Path):
    clips = []
    original = {}
    for name, color in (("flight-ruins-a1", "purple"), ("flight-forest-a1", "green")):
        folder = tmp_path / world.FLIGHTS / name
        folder.mkdir(parents=True)
        movie = folder / "camera-flight.mp4"
        subprocess.run([
            "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error",
            "-f", "lavfi", "-i", f"color=c={color}:s=320x180:r=8",
            "-frames:v", "16", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            str(movie)
        ], check=True, timeout=40)
        raw = movie.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        (folder / "flight-manifest.json").write_text(json.dumps({
            "frames": 16, "fps": 8, "outputSize": [320, 180],
            "videoSHA256": sha
        }), encoding="utf8")
        clips.append({"flightId": name, "startFrame": 0, "frameCount": 16})
        original[name] = sha

    def fake_verify(root, fid):
        return {"status": "WINDOWS_CAMERA_FLIGHT_VERIFIED",
                "videoSHA256": original[fid]}

    payload = {"filmId": "film-covered-ruins-forest-a1", "clips": clips,
               "fadeFrames": 3}
    with mock.patch.object(world, "verify_camera_flight", side_effect=fake_verify):
        result = world.render_world_transition(tmp_path, payload)
        assert result["status"] == "WINDOWS_TWO_WORLD_COVERED_CUT_READY_FOR_REVIEW"
        assert result["frames"] == 32
        assert result["fps"] == 8
        assert result["durationSeconds"] == 4
        film_path = tmp_path / result["relativePath"]
        assert film_path.is_file()
        assert result["videoSHA256"] == hashlib.sha256(film_path.read_bytes()).hexdigest()
        assert len(result["sampledFrames"]) == 6
        assert world.inspect_world_transition(tmp_path, payload["filmId"], 3)["sampleBase64"]
        assert world.verify_world_transition(tmp_path, payload["filmId"])[
            "status"] == "WINDOWS_TWO_WORLD_COVERED_CUT_VERIFIED"
        with pytest.raises(FileExistsError):
            world.render_world_transition(tmp_path, payload)
    for fid, digest in original.items():
        assert hashlib.sha256((tmp_path/world.FLIGHTS/fid/"camera-flight.mp4").read_bytes()).hexdigest()==digest
