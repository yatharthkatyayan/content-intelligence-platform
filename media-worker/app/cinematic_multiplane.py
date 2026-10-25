"""Pinned owner-provided moonlit-gothic-corridor 2.5D cinematic fly-through.

This opt-in, immutable proof of concept does not modify existing media-worker
creative production, already verified portal r1/r2, or source images.

Exactly six transparent depth cutouts and one opaque original landscape plate
are read from the Windows host's already mounted generated/images directory.
No caller-controlled paths, URLs, network calls, overwrites or uploads.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image

from .multiplane_depth_travel import ease, image_digest
from .asset_library import resolve_library_asset


router = APIRouter()
FMT = "CINEMATIC_MULTIPLANE_GOTHIC_V1"
OUTPUT_NAME = "multiplane-cinematic-gothic-cathedral-r1.mp4"
SIZE = (1080, 1920)
FPS = 24
DURATION_SECONDS = 8.0

# Same seven actual PNG downloads observed in Windows inventory issue #7071,
# not assumptions based on generator suggested filenames. Ordering is near to far.
# Digests stop accidental substitution of another local image with the same name.
ASSETS = (
    ("ChatGPT Image Oct 25, 2026, 01_18_30 AM.png",
     "f69683be994c6be40330ebc0d0cf725e27ff50a61e66df9c9cda9307a56bd139",
     "Torn crimson curtains and foreground ivy", 1.15, (0.50, 0.50)),
    ("ChatGPT Image Oct 25, 2026, 01_19_13 AM.png",
     "8c3a37fb6b71dd49b250a16c8f18a73085c36a3986161f1f4a90825eb51ffa86",
     "Nearest stone arch, candle lanterns and threshold", 2.10, (0.50, 0.49)),
    ("ChatGPT Image Oct 25, 2026, 01_19_20 AM.png",
     "2a2fffaa1f7e0dba34e700c60f13661630e6386185a3d150d131380cb217887f",
     "Suspended lanterns and banners", 3.25, (0.49, 0.72)),
    ("ChatGPT Image Oct 25, 2026, 01_19_26 AM.png",
     "1c7b77f95112c337a8d7c3e51d27a7db949ba4b769ab29793da062437e69f444",
     "Hooded stone statues on side columns", 4.65, (0.50, 0.50)),
    ("ChatGPT Image Oct 25, 2026, 01_19_31 AM.png",
     "ee5f7ce44c69a41606d3377cc3f5c3841aaeb193962efb190448d261f368eb59",
     "Mid-distance candlelit courtyard and stairs", 6.25, (0.50, 0.53)),
    ("ChatGPT Image Oct 25, 2026, 01_19_38 AM.png",
     "b963f631715b780c1027d6c113e9a4b23b328b1f264bccce6e4bd79015767333",
     "Last ruined gothic archway", 8.40, (0.50, 0.63)),
    ("ChatGPT Image Oct 25, 2026, 01_19_44 AM.png",
     "e82ba7d88a6f185c492774bc00a580f787e5d736c46ac0bf43c01795bf97f405",
     "Opaque moon, distant castle and lake", None, None),
)


def _load_scene(root: Path, strict_hashes: bool = True):
    base = (root.resolve() / "images").resolve()
    art, records = [], []
    for index, (name, expected_sha, description, depth, focus) in enumerate(ASSETS):
        path = (resolve_library_asset(root, name, expected_sha)
                if strict_hashes else (base / name).resolve())
        if not path.is_relative_to(base) or not path.is_file() or path.is_symlink():
            raise ValueError("Missing pinned cinematic layer " + str(index+1) +
                             " in generated/images: " + name)
        if path.stat().st_size > 20_000_000:
            raise ValueError("Pinned cinematic source image is unexpectedly large")
        digest = image_digest(path)
        if strict_hashes and digest != expected_sha:
            raise ValueError("Pinned source hash differs at cinematic layer " + str(index+1))
        with Image.open(path) as original:
            if original.format != "PNG":
                raise ValueError("Cinematic input must be actual PNG")
            if original.size != (941, 1672):
                raise ValueError("Pinned artwork size must match verified inventory 941x1672")
            if index < 6 and original.mode not in ("RGBA", "LA", "P"):
                raise ValueError("Cinematic layers 1-6 require real alpha transparency")
            if index < 6:
                a = original.convert("RGBA").getchannel("A")
                if a.getextrema() == (255, 255):
                    raise ValueError("Cinematic cutout lacks transparent pixels")
            art.append(original.convert("RGBA").resize(SIZE, Image.Resampling.LANCZOS))
        records.append({
            "number": index+1, "role": description, "filename": name,
            "depth": depth, "sha256": digest,
            "alphaRequired": index < 6,
        })
    return art[:6], art[6], records


def _warp(image: Image.Image, scale: float, focus: tuple[float, float],
          x_offset: float = 0, y_offset: float = 0):
    w, h = SIZE
    sx, sy = focus[0] * w, focus[1] * h
    inv = 1.0 / max(1e-6, scale)
    # Scale about independent physical opening of the current depth plane.
    return image.transform(
        SIZE, Image.Transform.AFFINE,
        (inv, 0, sx * (1-inv) - x_offset*inv,
         0, inv, sy * (1-inv) - y_offset*inv),
        resample=Image.Resampling.BICUBIC,
        fillcolor=(0, 0, 0, 0),
    )


def cinematic_frame_at(t: float, layers: list[Image.Image],
                       background: Image.Image) -> Image.Image:
    if len(layers) != 6 or background.size != SIZE:
        raise ValueError("Cinematic fly-through requires six 2D cutouts and one plate")
    t = ease(t)
    # Moonlit far plate remains present rather than popping out as an opaque
    # seventh foreground plane. A small constant background push completes
    # the 8-second camera move even after nearer architecture clears.
    back = _warp(background, 1.015 + .135 * t, (0.50, 0.48))
    if back.getchannel("A").getextrema()[0] != 255:
        # A subtle dark matte instead of exposing black video outside source.
        matte = Image.new("RGBA", SIZE, (9, 18, 39, 255))
        matte.alpha_composite(back)
        frame = matte
    else:
        frame = back
    last_depth = ASSETS[5][3]
    # The visual plane must be all but exited near the end; the last opaque
    # lake plate continues a subtle camera push after the arch passes.
    camera_z = t * (last_depth * .81)
    for idx in range(5, -1, -1):
        depth = ASSETS[idx][3]
        if camera_z >= depth:
            continue
        scale = depth / (depth-camera_z)
        if scale >= 6:
            continue
        # Soft passage through near-frame geometry avoids sudden disappearance
        # of statue/banners/stone pixels when their cutout no longer frames view.
        fade = max(0.0, min(1.0, (5.9-scale)/2.8))
        if fade <= 0:
            continue
        focus = ASSETS[idx][4]
        # Gentle lateral camera move. Far planes move less, no fast slide-show.
        offset_x = SIZE[0] * (.011 * t * (1.15/depth)) * scale
        offset_y = SIZE[1] * (-.006 * t * (1.15/depth)) * scale
        warped = _warp(layers[idx], scale, focus, offset_x, offset_y)
        if fade < 1.0:
            warped.putalpha(warped.getchannel("A").point(
                [round(k * fade) for k in range(256)]))
        frame.alpha_composite(warped)
    return frame.convert("RGB")


def render_cinematic_multiplane(media_root: Path, *, strict_hashes: bool = True) -> dict:
    root = media_root.resolve()
    output_dir = root / "videos"
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / OUTPUT_NAME
    sidecar = target.with_suffix(".json")
    lock = target.with_suffix(".lock")
    if target.exists() or sidecar.exists():
        raise FileExistsError("Cinematic POC r1 is immutable and already exists")
    lock_fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(lock_fd)
    try:
        if target.exists() or sidecar.exists():
            raise FileExistsError("Cinematic POC r1 already exists")
        layers, background, source_records = _load_scene(root, strict_hashes=strict_hashes)
        total_frames = int(FPS * DURATION_SECONDS)
        with tempfile.TemporaryDirectory(prefix=".cinematic-", dir=output_dir) as temp:
            tmp = Path(temp)
            video = tmp / OUTPUT_NAME
            proc = subprocess.Popen([
                "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
                "-f", "rawvideo", "-pixel_format", "rgb24",
                "-video_size", f"{SIZE[0]}x{SIZE[1]}",
                "-framerate", str(FPS), "-i", "pipe:0",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video),
            ], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                assert proc.stdin is not None
                for frame_idx in range(total_frames):
                    frame = cinematic_frame_at(
                        frame_idx / (total_frames-1), layers, background)
                    proc.stdin.write(frame.tobytes())
                proc.stdin.close()
                proc.stdin = None
                _, errors = proc.communicate(timeout=150)
                if proc.returncode:
                    raise RuntimeError("Cinematic FFmpeg encode failed: " +
                                       errors.decode(errors="replace")[-500:])
            except Exception:
                if proc.poll() is None:
                    proc.kill()
                proc.communicate()
                raise
            probe = subprocess.run([
                "ffprobe", "-v", "error", "-show_entries",
                "stream=width,height,r_frame_rate,nb_frames:format=duration",
                "-of", "json", str(video),
            ], check=True, capture_output=True, text=True, timeout=25)
            info = json.loads(probe.stdout)
            stream = next((s for s in info.get("streams", [])
                           if s.get("width") == SIZE[0]), None)
            if not stream or stream.get("height") != SIZE[1]:
                raise RuntimeError("Cinematic output resolution verification failed")
            if abs(float(info["format"]["duration"])-DURATION_SECONDS) > .03:
                raise RuntimeError("Cinematic output duration verification failed")
            result = {
                "formatType": FMT, "outputName": OUTPUT_NAME,
                "relativePath": str(target.relative_to(root)),
                "sha256": image_digest(video), "bytes": video.stat().st_size,
                "frameCount": total_frames, "width": SIZE[0], "height": SIZE[1],
                "fps": FPS, "durationSeconds": float(info["format"]["duration"]),
                "layers": source_records,
                "camera": {"motion": "DEPTH_TRAVEL_2_5D",
                           "durationSeconds": DURATION_SECONDS,
                           "cameraZEnd": ASSETS[5][3] * .81,
                           "depthExitFadeScaleRange": [3.1, 5.9],
                           "backgroundScale": [1.015, 1.15],
                           "easing": "SMOOTHSTEP"},
                "audio": False, "youtubePublished": False,
                "immutable": True,
            }
            receipt = tmp / (target.stem + ".json")
            receipt.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            if target.exists() or sidecar.exists():
                raise FileExistsError("Refusing to overwrite cinematic output")
            os.replace(video, target)
            os.replace(receipt, sidecar)
            return result
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/cinematic-gothic/render")
def render_cinematic_gothic():
    try:
        return render_cinematic_multiplane(
            Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except FileExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (OSError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except (subprocess.SubprocessError, RuntimeError) as exc:
        raise HTTPException(status_code=500, detail="Cinematic POC rendering failed") from exc
