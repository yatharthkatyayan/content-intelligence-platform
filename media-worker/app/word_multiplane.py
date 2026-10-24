"""Seven user-downloaded typography layers, ONE -> SEVEN, moving in apparent Z.

Opt-in fixed /poc endpoint. Reuses the proven Windows media-worker frame-FFmpeg
pipeline and does not alter earlier multiplane, Gothic, AMV or creative renders.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw

from .multiplane_depth_travel import ease, image_digest

router = APIRouter()
FORMAT = "WORD_DEPTH_TRAVEL_V1"
OUTPUT_NAME = "multiplane-words-one-to-seven-r1.mp4"
OUTPUT_NAME_R2 = "multiplane-words-one-to-seven-r2.mp4"
SIZE = (1080, 1920)
FPS = 24
SECONDS = 8.0
TRAVEL_SECONDS = 7.20
WORDS = (
    ("ONE", "ChatGPT Image Oct 25, 2026, 02_03_43 AM.png",
     "a62c8be77ff2e32987b5d4849d1a00e6397c82f4d2392217146d7792d3d06554"),
    ("TWO", "ChatGPT Image Oct 25, 2026, 02_03_53 AM.png",
     "8549c4ffe7325e12e02d9ed84487fe496afde2272655edfbce402578c46b319a"),
    ("THREE", "ChatGPT Image Oct 25, 2026, 02_04_00 AM.png",
     "3eced896b671d7899f4532cdaba56a68927310c8f79661f28054dba0376968ce"),
    ("FOUR", "ChatGPT Image Oct 25, 2026, 02_04_07 AM.png",
     "7e722588dca4658eec1e728247e016894cda8e0178c2a7f117639f6e53e8f179"),
    ("FIVE", "ChatGPT Image Oct 25, 2026, 02_04_13 AM.png",
     "e2fcf95d7701c6f1a20f7e61cc93894faec8fe047e8b5e2a352aeb9507a182a7"),
    ("SIX", "ChatGPT Image Oct 25, 2026, 02_04_20 AM.png",
     "d612f62a9362972cd6a2471c2ccdeec52018fe7ae5ad26903bc1f48a47b2fb24"),
    ("SEVEN", "ChatGPT Image Oct 25, 2026, 02_04_25 AM.png",
     "b7cae5f26b081297d709cf432f6be8b6b034840d8c44cfedbe109ca4186023e6"),
)


def _load_words(root: Path, verify_hash: bool = True):
    base = (root.resolve() / "images").resolve()
    images = []
    records = []
    for index, (word, filename, digest) in enumerate(WORDS):
        path = (base / filename).resolve()
        if not path.is_relative_to(base) or path.is_symlink() or not path.is_file():
            raise ValueError("Missing word layer: " + word)
        if path.stat().st_size > 20_000_000:
            raise ValueError("Word layer is unexpectedly large: " + word)
        observed = image_digest(path)
        if verify_hash and observed != digest:
            raise ValueError("Word layer hash changed: " + word)
        with Image.open(path) as original:
            if original.format != "PNG" or original.size != (941, 1672):
                raise ValueError("Unexpected PNG format or dimensions: " + word)
            if original.mode not in ("RGBA", "LA", "P"):
                raise ValueError("Word layer must have alpha: " + word)
            layer = original.convert("RGBA")
            minimum, maximum = layer.getchannel("A").getextrema()
            if minimum != 0 or maximum < 180:
                raise ValueError("Word layer alpha unusable: " + word)
            images.append(layer.resize(SIZE, Image.Resampling.LANCZOS))
        records.append({"number": index+1, "word": word, "filename": filename,
                        "sha256": observed, "alpha": True})
    return images, records


def _background():
    """Dark unobtrusive background rather than another picture layer."""
    w, h = SIZE
    bg = Image.new("RGBA", SIZE, (7, 10, 22, 255))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        dist = abs(y/h-.52)
        k = max(0, 1-dist*2)
        d.line((0, y, w, y),
               fill=(round(7+6*k), round(10+8*k), round(22+13*k),255))
    return bg


def _scale_word(image: Image.Image, scale: float, shift_x: float = 0.0,
                shift_y: float = 0.0, opacity: float = 1.0):
    """Inverse affine: cap memory even for extreme close-up pass-through frames."""
    w, h = SIZE
    inv = 1.0/max(scale, 0.001)
    cx, cy = .5*w, .5*h
    warped = image.transform(
        SIZE, Image.Transform.AFFINE,
        (inv, 0, cx-(cx+shift_x)*inv,
         0, inv, cy-(cy+shift_y)*inv),
        resample=Image.Resampling.BICUBIC,
        fillcolor=(0, 0, 0, 0),
    )
    if opacity < 1:
        opacity = max(0.0, min(1.0, opacity))
        warped.putalpha(warped.getchannel("A").point(
            [round(v*opacity) for v in range(256)]))
    return warped


def _smooth_window(x: float):
    return ease(max(0.0,min(1.0,x)))


def frame_at(seconds: float, layers: list[Image.Image],
             background: Image.Image, refined: bool = False) -> Image.Image:
    """Progressively enlarge current plane, uncover the next, then pass it.

    Unlike a pile of full-size opaque text cards, only adjacent Z planes
    participate per segment: the receding word stays readable, and the upcoming
    word grows out of the gap. The current plane pushes off-axis as it crosses
    the camera, with a short visibility feather rather than a hard disappear.
    """
    if len(layers) != 7:
        raise ValueError("Must have exactly seven word planes")
    position = min(6.0, max(0.0, seconds) / TRAVEL_SECONDS * 6.0)
    index = min(6, int(position))
    phase = position-index
    frame = background.copy()
    if index == 6:
        # A deliberate short end hold ensures the final word can be read.
        frame.alpha_composite(_scale_word(layers[6], .78 if refined else 1.0))
        return frame.convert("RGB")
    # r2: hold each title fully legible before rushing past it. All seven PNGs
    # are nearly canvas-wide, so starting at 1x cut letters at the sides.
    # Enter/exit scales match at exactly .78x for continuity at layer boundaries.
    in_ease = _smooth_window(phase)
    if refined:
        next_scale = .17 + .61 * in_ease
        next_opacity = .15 + .85 * _smooth_window((phase-.30)/.67)
    else:
        next_scale = .19 + .81 * in_ease
        next_opacity = .28 + .72 * _smooth_window((phase-.08)/.85)
    frame.alpha_composite(_scale_word(
        layers[index+1], next_scale, opacity=next_opacity))
    # Current word approaches the viewer at increasingly strong perspective.
    # Steering around the letters in the final third evokes passing *between*
    # typography planes rather than a centered flat Ken Burns zoom.
    if refined:
        push = _smooth_window((phase-.27)/.72)
        zoom = .78 + 4.55 * push
        exit_p = _smooth_window((phase-.58)/.41)
        visibility = 1.0 - _smooth_window((phase-.79)/.19)
    else:
        zoom = 1.0 + 4.2 * in_ease
        exit_p = _smooth_window((phase-.57)/.42)
        visibility = 1.0 - _smooth_window((phase-.72)/.25)
    direction = -1 if index % 2 == 0 else 1
    shift_x = direction * SIZE[0] * 1.22 * exit_p
    shift_y = -SIZE[1] * .07 * exit_p
    if visibility > 0:
        frame.alpha_composite(_scale_word(
            layers[index], zoom, shift_x, shift_y, visibility))
    return frame.convert("RGB")


def render_words(root: Path, *, verify_hash: bool = True,
                 revision: str = "r1") -> dict:
    if revision not in ("r1", "r2"):
        raise ValueError("Unsupported word depth revision")
    name = OUTPUT_NAME_R2 if revision == "r2" else OUTPUT_NAME
    root = root.resolve()
    folder = root / "videos"
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / name
    sidecar = output.with_suffix(".json")
    lock = output.with_suffix(".lock")
    if output.exists() or sidecar.exists():
        raise FileExistsError("Immutable seven-word r1 already exists")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    try:
        if output.exists() or sidecar.exists():
            raise FileExistsError("Immutable seven-word r1 already exists")
        layers, records = _load_words(root, verify_hash=verify_hash)
        bg = _background()
        frames = round(FPS*SECONDS)
        with tempfile.TemporaryDirectory(prefix=".words-depth-", dir=folder) as temp:
            tmp = Path(temp)
            video = tmp / name
            process = subprocess.Popen([
                "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
                "-f", "rawvideo", "-pixel_format", "rgb24",
                "-video_size", f"{SIZE[0]}x{SIZE[1]}",
                "-framerate", str(FPS), "-i", "pipe:0",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video),
            ], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                assert process.stdin is not None
                for i in range(frames):
                    frame = frame_at(i/FPS, layers, bg, refined=(revision == "r2"))
                    process.stdin.write(frame.tobytes())
                process.stdin.close()
                process.stdin = None
                _, stderr = process.communicate(timeout=150)
                if process.returncode:
                    raise RuntimeError("FFmpeg word-POC encoding failed: " +
                                       stderr.decode(errors="replace")[-600:])
            except Exception:
                if process.poll() is None:
                    process.kill()
                process.communicate()
                raise
            probe = subprocess.run([
                "ffprobe", "-v", "error", "-show_entries",
                "stream=width,height,r_frame_rate,nb_frames:format=duration",
                "-of", "json", str(video),
            ], capture_output=True, text=True, timeout=25, check=True)
            result_probe = json.loads(probe.stdout)
            stream = next((s for s in result_probe.get("streams", [])
                           if s.get("width") == SIZE[0]), None)
            if not stream or stream["height"] != SIZE[1]:
                raise RuntimeError("Word-POC video dimensions failed ffprobe")
            if abs(float(result_probe["format"]["duration"])-SECONDS) > .03:
                raise RuntimeError("Word-POC duration failed ffprobe")
            result = {
                "formatType": FORMAT, "outputName": name, "revision": revision,
                "relativePath": str(output.relative_to(root)),
                "sha256": image_digest(video), "bytes": video.stat().st_size,
                "width": SIZE[0], "height": SIZE[1],
                "fps": FPS, "durationSeconds": float(result_probe["format"]["duration"]),
                "frameCount": frames, "layers": records,
                "layerOrder": [w[0] for w in WORDS],
                "camera": {"mode": "CONTINUOUS_SEQUENTIAL_DEPTH_TRAVEL",
                           "transitions": 6, "movementSeconds": TRAVEL_SECONDS,
                           "finalHoldSeconds": round(SECONDS-TRAVEL_SECONDS,3),
                           "exitMotion": "ALTERNATING_LATERAL_PASS",
                           "background": "DARK_GRADIENT",
                           "readableInitialHold": revision == "r2",
                           "baselineScale": .78 if revision == "r2" else 1.0},
                "audio": False, "youtubePublished": False, "immutable": True,
            }
            receipt = tmp / (output.stem+".json")
            receipt.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
            if output.exists() or sidecar.exists():
                raise FileExistsError("Refusing to overwrite existing word output")
            os.replace(video,output)
            os.replace(receipt,sidecar)
            return result
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/words/render")
def word_multiplane_render():
    try:
        return render_words(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except (subprocess.SubprocessError, RuntimeError) as e:
        raise HTTPException(status_code=500, detail="Word depth-travel render failed") from e


@router.post("/api/v1/media/multiplane-depth-travel/words/r2/render")
def word_multiplane_render_r2():
    try:
        return render_words(Path(os.getenv("MEDIA_ROOT", "/app/generated")),
                            revision="r2")
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except (subprocess.SubprocessError, RuntimeError) as e:
        raise HTTPException(status_code=500, detail="Word r2 depth-travel render failed") from e
