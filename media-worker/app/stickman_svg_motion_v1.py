"""A single deterministic 4-second TRUE SVG motion test from local resvg frames.

The Node renderer draws each pose in SVG; media worker assembles PNG frames
via existing FFmpeg into a host-bind-mounted MP4. No scripts, URLs, raw caller
paths, background downloads, GPU or model invocation. NOT production-approved.
"""
from __future__ import annotations
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen

from fastapi import HTTPException

BASE = os.environ.get("STICKMAN_RENDERER_BASE_URL", "http://stickman-renderer:8095").rstrip("/")
FRAMES_DIR_NAME = "stickman-svg-motion-frames-v1"
VIDEO_NAME = "stickman-svg-vector-chase-v1.mp4"
SVG_NAME = "stickman-svg-hero-motion-v1.svg"
PNG_NAME = "stickman-svg-hero-motion-v1.png"
FPS = 24
COUNT = 96
DURATION = 4.0
FILES = {
    "frameDirectory": "generated/" + FRAMES_DIR_NAME,
    "stillSvg": "generated/images/" + SVG_NAME,
    "stillPng": "generated/images/" + PNG_NAME,
}


def _api(action: str) -> dict:
    endpoints = {
        "render": ("POST", "/api/v1/stickman/svg-motion-v1/render-frames"),
        "inspect": ("GET", "/api/v1/stickman/svg-motion-v1/inspect"),
        "preview": ("GET", "/api/v1/stickman/svg-motion-v1/preview"),
    }
    if action not in endpoints:
        raise ValueError("Only fixed svg-motion benchmark actions allowed")
    method, endpoint = endpoints[action]
    req = Request(BASE + endpoint, method=method,
                  data=b"{}" if method == "POST" else None,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=210 if action == "render" else 25) as response:
            result = json.loads(response.read(230000).decode("utf-8"))
    except (HTTPError, URLError, OSError, ValueError) as error:
        raise HTTPException(status_code=503,
                            detail="Local SVG motion renderer unreachable: " + str(error)[:210]) from error
    if not isinstance(result, dict):
        raise HTTPException(status_code=502, detail="Bad SVG renderer response")
    for key, expected in FILES.items():
        if result.get(key) != expected:
            raise HTTPException(status_code=502, detail="SVG renderer returned unknown file location")
    if (result.get("frameCount"), result.get("fps"), result.get("width"),
        result.get("height"), result.get("durationSeconds")) != (COUNT, FPS, 1080, 1920, DURATION):
        raise HTTPException(status_code=502, detail="SVG renderer returned invalid frame geometry")
    if result.get("renderer") != "RESVG_TRUE_VECTOR_GEOMETRY":
        raise HTTPException(status_code=502, detail="Renderer did not use true SVG geometry")
    if result.get("onScreenText") is not False or result.get("productionReady") is not False:
        raise HTTPException(status_code=502, detail="SVG render approval/text invariant broken")
    for key in ("svgSha256", "pngSha256"):
        if not re.fullmatch("[0-9a-f]{64}", str(result.get(key, ""))):
            raise HTTPException(status_code=502, detail="Missing full SVG/PNG SHA")
    if action == "preview":
        if (result.get("previewMimeType"), result.get("previewWidth"),
            result.get("previewHeight")) != ("image/png", 270, 480):
            raise HTTPException(status_code=502, detail="Untrusted preview dimensions")
        preview = result.get("previewBase64")
        if not isinstance(preview, str) or len(preview)>135000:
            raise HTTPException(status_code=502, detail="Unbounded preview")
    return result


def _probe(path: Path) -> dict:
    cmd = ["ffprobe", "-v", "error", "-show_entries",
           "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate",
           "-of", "json", str(path)]
    got = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=30)
    info = json.loads(got.stdout)
    v = next((part for part in info.get("streams", []) if part.get("codec_type") == "video"), {})
    duration = float(info["format"]["duration"])
    if (v.get("codec_name"), v.get("width"), v.get("height"),
        v.get("avg_frame_rate")) != ("h264", 1080, 1920, "24/1") or abs(duration-4)>0.05:
        raise RuntimeError("SVG motion video failed exact H264/geometry/time checks")
    return {"filePath": "generated/videos/" + VIDEO_NAME,
            "width": 1080, "height": 1920, "fps": FPS,
            "durationSeconds": duration, "sizeBytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "renderer": "RESVG_TRUE_VECTOR_GEOMETRY", "onScreenText": False,
            "audioPresent": False, "productionReady": False}


def inspect_frames(media_root: Path) -> None:
    frames = media_root / FRAMES_DIR_NAME
    images = media_root / "images"
    if frames.resolve().parent != media_root.resolve():
        raise RuntimeError("Invalid fixed SVG motion frame root")
    files = sorted(frames.iterdir())
    expected = [f"frame-{i:03d}.png" for i in range(COUNT)]
    if [item.name for item in files] != expected:
        raise RuntimeError("Missing, unexpected or reordered SVG video frames")
    for file in files:
        if not file.is_file() or file.stat().st_size<6000:
            raise RuntimeError("A generated SVG raster frame is empty")
    svg = (images/SVG_NAME).read_text(encoding="utf-8")
    if not svg.startswith('<svg') or re.search(r'<(?:text|script|image|foreignObject)\b', svg, re.I):
        raise RuntimeError("Expected text-free true SVG still source")
    header = (images/PNG_NAME).read_bytes()[:24]
    if header[:8] != b"\x89PNG\r\n\x1a\n" or (
        int.from_bytes(header[16:20], "big"),int.from_bytes(header[20:24], "big")
    ) != (1080,1920):
        raise RuntimeError("True SVG preview PNG malformed")


def render(video_dir: Path) -> dict:
    video_dir = Path(video_dir)
    video_dir.mkdir(parents=True, exist_ok=True)
    final = video_dir / VIDEO_NAME
    if final.exists():
        return {"status": "ALREADY_PRESENT", **_probe(final)}
    result = _api("render")
    root = video_dir.parent
    inspect_frames(root)
    frames = root / FRAMES_DIR_NAME
    with tempfile.TemporaryDirectory(prefix="svg-motion-encode-", dir=video_dir) as temp:
        draft = Path(temp) / VIDEO_NAME
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
               "-framerate", str(FPS), "-start_number", "0",
               "-i", str(frames/"frame-%03d.png"), "-frames:v", str(COUNT),
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart",
               str(draft)]
        subprocess.run(cmd, check=True, capture_output=True, timeout=210)
        _probe(draft)
        if final.exists():
            raise RuntimeError("Immutable SVG motion video already exists")
        draft.rename(final)
    return {"status": "RENDERED", **_probe(final),
            "stillSvg": result["stillSvg"], "stillPng": result["stillPng"],
            "svgSha256": result["svgSha256"], "pngSha256": result["pngSha256"]}


def inspect_preview() -> dict:
    return _api("preview")
