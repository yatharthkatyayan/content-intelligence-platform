"""Original Film01 P05 8-second mirror-acting VECTOR sample, not final movie.

Only fixed internal renderer endpoint and generated subpaths. Scene PNGs have
actual resvg geometry, native 1080x1920, then FFmpeg encodes silent H264 to
test character acting independently of yet-unfinished feature-length sound.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from fastapi import HTTPException

BASE = os.getenv("STICKMAN_RENDERER_BASE_URL", "http://stickman-renderer:8095").rstrip("/")
FRAME_FOLDER = "stickman-film01-mirror-acting-frames-v1"
SVG_NAME = "stickman-film01-mirror-acting-still-v1.svg"
PNG_NAME = "stickman-film01-mirror-acting-still-v1.png"
VIDEO_NAME = "stickman-film01-mirror-acting-benchmark-v1.mp4"
COUNT = 192
RATE = 24
DURATION = 8.0
EXPECTED = {
    "frameDirectory": "generated/" + FRAME_FOLDER,
    "stillSvg": "generated/images/" + SVG_NAME,
    "stillPng": "generated/images/" + PNG_NAME,
}


def _request(stage: str) -> dict:
    endpoints = {
        "render": ("POST", "/api/v1/stickman/film01/mirror-acting-v1/render-frames"),
        "inspect": ("GET", "/api/v1/stickman/film01/mirror-acting-v1/inspect"),
        "preview": ("GET", "/api/v1/stickman/film01/mirror-acting-v1/preview"),
    }
    if stage not in endpoints:
        raise ValueError("Film01 benchmark stages are not open ended")
    method, path = endpoints[stage]
    req = Request(BASE + path, method=method, data=b"{}" if method == "POST" else None,
                  headers={"content-type": "application/json"})
    try:
        with urlopen(req, timeout=240 if stage == "render" else 35) as result:
            value = json.loads(result.read(400000).decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
        raise HTTPException(status_code=503, detail="Original SVG film01 local sidecar not ready: " +
                            str(error)[:160]) from error
    if not isinstance(value, dict):
        raise HTTPException(status_code=502, detail="Original SVG sidecar did not return JSON map")
    if stage == "preview":
        if value.get("filmId") != "original.stickman.mirror-took-my-life.01":
            raise HTTPException(status_code=502, detail="Wrong film preview identity")
        samples = value.get("previews")
        if not isinstance(samples, list) or len(samples) != 2:
            raise HTTPException(status_code=502, detail="Invalid bounded preview collection")
        for i, sample in enumerate(samples):
            if (sample.get("frame"), sample.get("width"), sample.get("height"), sample.get("mimeType")) != (
                    (16, 270, 480, "image/png") if i == 0 else (118, 270, 480, "image/png")):
                raise HTTPException(status_code=502, detail="Invalid SVG frame preview dimensions")
            if not isinstance(sample.get("previewBase64"), str) or len(sample["previewBase64"]) > 140000:
                raise HTTPException(status_code=502, detail="Unbounded SVG frame thumbnail")
        if value.get("onScreenText") is not False or value.get("productionReady") is not False:
            raise HTTPException(status_code=502, detail="Original film approval violation")
        return value
    for key, name in EXPECTED.items():
        if value.get(key) != name:
            raise HTTPException(status_code=502, detail="Untrusted output path "+key)
    if (value.get("width"), value.get("height"), value.get("fps"),
        value.get("durationSeconds"), value.get("frameCount")) != (
            1080, 1920, RATE, DURATION, COUNT):
        raise HTTPException(status_code=502, detail="Invalid SVG animation clock/geometry")
    if value.get("renderer") != "RESVG_ORIGINAL_ANIMATED_ACTING" or value.get("onScreenText") is not False:
        raise HTTPException(status_code=502, detail="Film01 is not no-text native vector acting")
    if value.get("productionReady") is not False or value.get("fullFilmRendered") is not False:
        raise HTTPException(status_code=502, detail="Film01 benchmark cannot approve final film")
    for key in ("svgSha256", "pngSha256"):
        if not re.fullmatch(r"[a-f0-9]{64}", str(value.get(key, ""))):
            raise HTTPException(status_code=502, detail="Missing original SVG file proof")
    return value


def _probe(path: Path) -> dict:
    ff = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True, timeout=30
    )
    meta = json.loads(ff.stdout)
    video = next((x for x in meta.get("streams", []) if x.get("codec_type") == "video"), {})
    duration = float(meta["format"]["duration"])
    if (video.get("codec_name"), video.get("width"), video.get("height"),
        video.get("avg_frame_rate")) != ("h264", 1080, 1920, "24/1") or abs(duration - DURATION) > .05:
        raise RuntimeError("Film01 benchmark MP4 corrupt or wrong dimension/time")
    if any(x.get("codec_type") == "audio" for x in meta.get("streams", [])):
        raise RuntimeError("Silent film01 acting test unexpectedly contains audio")
    return {"filePath": "generated/videos/" + VIDEO_NAME, "width": 1080, "height": 1920,
            "fps": RATE, "durationSeconds": duration, "sizeBytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "audioPresent": False, "renderer": "RESVG_ORIGINAL_ANIMATED_ACTING",
            "productionReady": False, "fullFilmRendered": False, "onScreenText": False}


def _inspect_files(media_root: Path):
    frames = media_root / FRAME_FOLDER
    expected = [f"frame-{i:03d}.png" for i in range(COUNT)]
    files = sorted(frames.iterdir())
    if [x.name for x in files] != expected:
        raise RuntimeError("Unexpected / missing SVG film01 acting frames")
    for path in files:
        if not path.is_file() or path.stat().st_size < 8000:
            raise RuntimeError("Blank original SVG frame")
    source = (media_root / "images" / SVG_NAME).read_text("utf-8")
    if not source.startswith("<svg") or re.search(r"<(?:text|image|script|foreignObject)\b", source, re.I):
        raise RuntimeError("Missing vector art source or forbidden in-frame text")
    png = (media_root / "images" / PNG_NAME).read_bytes()
    if png[:8] != b"\x89PNG\r\n\x1a\n" or int.from_bytes(png[16:20], "big") != 1080 or \
            int.from_bytes(png[20:24], "big") != 1920:
        raise RuntimeError("Film01 original image must be a real full-resolution SVG raster")


def render(video_dir: Path) -> dict:
    video_dir = Path(video_dir)
    video_dir.mkdir(parents=True, exist_ok=True)
    target = video_dir / VIDEO_NAME
    if target.exists():
        return {"status": "ALREADY_PRESENT", **_probe(target)}
    response = _request("render")
    parent = video_dir.parent
    _inspect_files(parent)
    with tempfile.TemporaryDirectory(prefix="film01-acting-encode-", dir=video_dir) as temp:
        draft = Path(temp) / VIDEO_NAME
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-framerate", str(RATE), "-start_number", "0",
             "-i", str(parent / FRAME_FOLDER / "frame-%03d.png"),
             "-frames:v", str(COUNT),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart",
             str(draft)],
            capture_output=True, check=True, timeout=240
        )
        _probe(draft)
        if target.exists():
            raise RuntimeError("Refuse overwrite existing immutable film01 preview")
        draft.rename(target)
    return {"status": "RENDERED", **_probe(target),
            "stillSvg": response["stillSvg"], "stillPng": response["stillPng"],
            "svgSha256": response["svgSha256"], "pngSha256": response["pngSha256"]}


def preview() -> dict:
    return _request("preview")
