"""Opt-in 2.5D depth-travel proof of concept. No existing creative-render defaults change.

Seven RGBA 2D planes occupy increasing camera depths. A perspective-inspired
virtual camera passes each plane; camera-relative scaling, lateral parallax and
alpha openings reveal what lies behind it. An eighth *backplate*, not a counted
plane, fills uncovered pixels. All assets/output remain under MEDIA_ROOT.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw
from pydantic import BaseModel, Field, model_validator


router = APIRouter()
FMT = "MULTIPLANE_DEPTH_TRAVEL_POC_V1"
DEPTHS = (1.2, 2.4, 3.6, 4.8, 6.0, 7.2, 8.4)
COLORS = (
    (56, 213, 229), (118, 139, 253), (210, 105, 249),
    (247, 132, 173), (255, 172, 115), (143, 225, 175),
    (249, 214, 112),
)
RENDER_SIZES = {"PREVIEW_540": (540, 960), "PORTRAIT_1080": (1080, 1920)}
MAX_SOURCE_BYTES = 20 * 1024 * 1024


class MultiplaneLayer(BaseModel):
    image: str = Field(min_length=5, max_length=220)
    depth: float = Field(gt=0, le=30)


class MultiplanePOCRequest(BaseModel):
    formatType: str = FMT
    outputName: str = Field(
        default="multiplane-depth-travel-seven-layers-r1.mp4",
        pattern=r"^multiplane-[A-Za-z0-9][A-Za-z0-9._-]{2,92}\.mp4$",
    )
    demo: bool = True
    layers: list[MultiplaneLayer] = Field(default_factory=list, max_length=7)
    durationSeconds: float = Field(default=6.0, ge=3.0, le=8.0)
    fps: int = Field(default=24, ge=24, le=30)
    renderSize: str = "PORTRAIT_1080"
    driftX: float = Field(default=0.012, ge=-0.04, le=0.04)
    driftY: float = Field(default=-0.006, ge=-0.04, le=0.04)

    @model_validator(mode="after")
    def validate_poc(self):
        if self.formatType != FMT:
            raise ValueError("Unsupported multiplane formatType")
        if self.fps not in (24, 30):
            raise ValueError("fps must be 24 or 30")
        if self.renderSize not in RENDER_SIZES:
            raise ValueError("renderSize must be PREVIEW_540 or PORTRAIT_1080")
        if self.demo:
            if self.layers:
                raise ValueError("demo=true builds its own layers; omit layers")
        else:
            if len(self.layers) != 7:
                raise ValueError("Exactly seven ordered RGBA image layers required")
            depths = [layer.depth for layer in self.layers]
            if any(b <= a for a, b in zip(depths, depths[1:])):
                raise ValueError("Layer depths must strictly increase front to back")
        return self


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def image_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _demo_backplate(size: tuple[int, int]) -> Image.Image:
    """Non-AI abstract horizon visible beyond the seventh portal."""
    w, h = size
    im = Image.new("RGBA", size, (11, 15, 38, 255))
    d = ImageDraw.Draw(im)
    for y in range(h):
        v = y / h
        d.line((0, y, w, y), fill=(
            round(9 + 27 * v), round(14 + 14 * v),
            round(40 + 40 * (1 - v)), 255,
        ))
    cx, cy = w // 2, int(h * .49)
    for k in range(9, 0, -1):
        r = int(w * (.042 + .019 * k))
        alpha_color = (
            min(255, 35 + 13 * (9 - k)),
            min(255, 48 + 19 * (9 - k)),
            min(255, 90 + 10 * (9 - k)), 255,
        )
        d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=alpha_color)
    d.ellipse((cx-int(w*.07),cy-int(w*.07),cx+int(w*.07),cy+int(w*.07)),
              fill=(255, 239, 173, 255))
    d.polygon(((0,h), (w,h), (int(w*.55),cy + int(h*.16)),
               (int(w*.45),cy + int(h*.16))), fill=(12, 15, 34, 255))
    for k in range(1, 8):
        yy = int(cy + h * (.15 + .09 * (k/7)**1.6))
        d.line((0, yy, w, yy), fill=(72, 69, 111, 255), width=max(1, w//520))
    return im


def _demo_portal(index: int, size: tuple[int, int]) -> Image.Image:
    """Each independently transparent portal is a 2D image, not 3D geometry."""
    w, h = size
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    center_x = w // 2
    center_y = int(h * .50)
    outer_w = int(w * (.88 - .064 * index))
    outer_h = int(h * (.78 - .059 * index))
    left, top = center_x - outer_w//2, center_y - outer_h//2
    right, bottom = center_x + outer_w//2, center_y + outer_h//2
    thick = max(4, int(w * (.103 - .005 * index)))
    color = COLORS[index]
    # Opaque coloured frame and transparent inner opening: actual pass-through.
    d.rounded_rectangle((left, top, right, bottom), radius=max(2,outer_w//4),
                        fill=(*color, 248))
    d.rounded_rectangle(
        (left+thick,top+thick,right-thick,bottom-thick),
        radius=max(2,outer_w//4-thick), fill=(0,0,0,0),
    )
    d.rounded_rectangle((left+2,top+2,right-2,bottom-2),
                        radius=max(2,outer_w//4), outline=(255,255,239,190),
                        width=max(1,w//270))
    # Carved motifs and side indicators live on the same independent plane.
    for side in (-1, 1):
        edge_x = center_x + side * (outer_w//2 - thick//2)
        for mark in range(3):
            cy = top + int(outer_h * (.30 + .20*mark))
            r = max(2,thick//6)
            d.ellipse((edge_x-r,cy-r,edge_x+r,cy+r),
                      fill=(255,245,215,215))
    d.line((left+thick//2, bottom-thick//2,
            right-thick//2, bottom-thick//2),
           fill=(255,239,200,160), width=max(2,thick//8))
    return im


def demo_images(size: tuple[int, int]) -> tuple[list[Image.Image], list[float], Image.Image]:
    return ([_demo_portal(i, size) for i in range(7)],
            list(DEPTHS), _demo_backplate(size))


def _safe_png(root: Path, raw: str) -> Path:
    # Only previously curated local input files; no HTTP, arbitrary worker paths,
    # symlink escapes or cross-project data access.
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{3,215}\.png", raw):
        raise ValueError("Image paths must be relative PNG names")
    if ".." in Path(raw).parts or raw.startswith("/") or "\\" in raw:
        raise ValueError("Image path traversal is not allowed")
    base = (root / "images" / "multiplane-poc").resolve()
    path = (base / raw).resolve()
    if not path.is_relative_to(base) or not path.is_file():
        raise ValueError("Image is absent or outside generated/images/multiplane-poc")
    if path.stat().st_size > MAX_SOURCE_BYTES:
        raise ValueError("Layer image exceeds 20MB")
    return path


def load_custom_layers(root: Path, specs: list[MultiplaneLayer],
                       size: tuple[int, int]) -> tuple[list[Image.Image], list[float], list[dict]]:
    images = []
    records = []
    for spec in specs:
        path = _safe_png(root, spec.image)
        with Image.open(path) as original:
            if original.format != "PNG":
                raise ValueError("Only real PNG image layers are supported")
            if max(original.size) > 4096 or min(original.size) < 100:
                raise ValueError("Layer dimensions must be 100..4096 pixels")
            if original.mode not in ("RGBA", "LA", "P") or (
                original.mode == "P" and "transparency" not in original.info
            ):
                raise ValueError("Layer PNGs must carry transparency")
            image = original.convert("RGBA")
        if image.size != size:
            # Same normalized view canvas for each depth plane, not unconstrained
            # stretched movement on a mismatched image aspect ratio.
            ow, oh = image.size
            w, h = size
            if abs(ow / oh - w / h) > 0.015:
                raise ValueError("Layer aspect ratio must match portrait output")
            image = image.resize(size, Image.Resampling.LANCZOS)
        images.append(image)
        records.append({"image": str(path.relative_to(root.resolve())),
                        "depth": spec.depth, "sha256": image_digest(path)})
    return images, [s.depth for s in specs], records


def layer_transform(image: Image.Image, size: tuple[int, int],
                    depth: float, camera_z: float, drift_x: float,
                    drift_y: float) -> Optional[Image.Image]:
    """Crop-safe inverse affine avoids allocating gigantic scaled bitmaps."""
    if camera_z >= depth:
        return None
    scale = depth / (depth - camera_z)
    # Inner window is already beyond the viewing bounds by this zoom: dropping
    # the passed layer cannot cause a late transparent-frame pop.
    if scale >= 3.75:
        return None
    w, h = size
    cx, cy = w/2, h/2
    dx = w * drift_x * scale * (1.2/depth)
    dy = h * drift_y * scale * (1.2/depth)
    inverse = 1.0 / scale
    return image.transform(
        size, Image.Transform.AFFINE,
        (inverse, 0, cx-(cx+dx)*inverse,
         0, inverse, cy-(cy+dy)*inverse),
        resample=Image.Resampling.BICUBIC,
        fillcolor=(0,0,0,0),
    )


def travel_depth_for_visual_clearance(depths: list[float]) -> float:
    return depths[-1] * (1.0 - 1.0 / 3.75) + .06


def frame_at(progress: float, layers: list[Image.Image], depths: list[float],
             backplate: Image.Image, drift_x: float, drift_y: float) -> Image.Image:
    if len(layers) != 7 or len(depths) != 7:
        raise ValueError("Exactly seven depth planes required")
    # Keep all seven layer exits spread across the clip rather than clearing
    # the distant planes early and holding a static background for 2 seconds.
    # Once a portal exceeds 3.75x it already fills the field of view: reaching
    # that visual exit, not singular planar Z, is the POC pass-through moment.
    t = ease(progress)
    camera_z = t * travel_depth_for_visual_clearance(depths)
    size = backplate.size
    frame = backplate.copy()
    # Back -> front: transparent holes correctly reveal the next plane.
    for image, depth in reversed(list(zip(layers, depths))):
        warped = layer_transform(
            image, size, depth, camera_z,
            drift_x * math.sin(t * math.pi * .85),
            drift_y * math.sin(t * math.pi * .9),
        )
        if warped is not None:
            frame.alpha_composite(warped)
    return frame.convert("RGB")


def _encode_video(path: Path, layers: list[Image.Image], depths: list[float],
                  background: Image.Image, request: MultiplanePOCRequest) -> int:
    w, h = background.size
    count = round(request.durationSeconds * request.fps)
    cmd = [
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", str(w) + "x" + str(h),
        "-framerate", str(request.fps), "-i", "pipe:0",
        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path),
    ]
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        assert process.stdin is not None
        for i in range(count):
            frame = frame_at(
                i / (count-1), layers, depths, background,
                request.driftX, request.driftY,
            )
            process.stdin.write(frame.tobytes())
        process.stdin.close()
        process.stdin = None
        _, errors = process.communicate(timeout=150)
        if process.returncode != 0:
            raise RuntimeError("FFmpeg failed: " + errors.decode(errors="replace")[-800:])
    except Exception:
        if process.poll() is None:
            process.kill()
        process.communicate()
        raise
    return count


def render_multiplane_poc(request: MultiplanePOCRequest, media_root: Path) -> dict:
    root = media_root.resolve()
    out_dir = root / "videos"
    out_dir.mkdir(parents=True, exist_ok=True)
    output = out_dir / request.outputName
    manifest = output.with_suffix(".json")
    lock = output.with_suffix(".lock")
    if output.exists() or manifest.exists():
        raise FileExistsError("Review output already exists; choose a new revision name")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as e:
        raise FileExistsError("Another render is using that output filename") from e
    os.close(fd)
    try:
        if output.exists() or manifest.exists():
            raise FileExistsError("Review output already exists")
        size = RENDER_SIZES[request.renderSize]
        if request.demo:
            layers, depths, backplate = demo_images(size)
            image_records = [{"generatedDemoPlane": n+1, "depth": depth}
                             for n, depth in enumerate(depths)]
        else:
            layers, depths, image_records = load_custom_layers(root, request.layers, size)
            backplate = _demo_backplate(size)
        with tempfile.TemporaryDirectory(prefix=".multiplane-", dir=out_dir) as tmp:
            temp_path = Path(tmp) / request.outputName
            count = _encode_video(temp_path, layers, depths, backplate, request)
            probe = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries",
                 "stream=width,height,r_frame_rate,nb_frames:format=duration",
                 "-of", "json", str(temp_path)],
                capture_output=True, text=True, timeout=25, check=True,
            )
            info = json.loads(probe.stdout)
            video_stream = next((s for s in info.get("streams", [])
                                 if s.get("width") == size[0]), None)
            if not video_stream or video_stream.get("height") != size[1]:
                raise RuntimeError("Rendered MP4 dimensions failed ffprobe verification")
            digest = image_digest(temp_path)
            record = {
                "formatType": FMT, "outputName": request.outputName,
                "relativePath": str(output.relative_to(root)), "sha256": digest,
                "bytes": temp_path.stat().st_size, "frameCount": count,
                "width": size[0], "height": size[1],
                "fps": request.fps, "durationSeconds": float(info["format"]["duration"]),
                "demo": request.demo, "layers": image_records,
                "camera": {"travelDepth": travel_depth_for_visual_clearance(depths), "driftX": request.driftX,
                           "driftY": request.driftY, "easing": "SMOOTHSTEP"},
                "audio": False, "youtubePublished": False,
            }
            temp_manifest = Path(tmp) / (output.stem + ".json")
            temp_manifest.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            # Commit only after ffprobe. Never replace old outputs.
            if output.exists() or manifest.exists():
                raise FileExistsError("Output appeared during render; refusing overwrite")
            os.replace(temp_path, output)
            os.replace(temp_manifest, manifest)
            return record
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/poc")
def render_multiplane_depth_travel_poc(request: MultiplanePOCRequest):
    """Windows worker only; immutable generated/videos MP4 + manifest."""
    try:
        return render_multiplane_poc(
            request, Path(os.getenv("MEDIA_ROOT", "/app/generated"))
        )
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, FileNotFoundError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except (OSError, subprocess.SubprocessError, RuntimeError) as e:
        raise HTTPException(
            status_code=500, detail="Multiplane POC failed: " + type(e).__name__,
        ) from e


def inspect_cinematic_image_inventory(media_root: Path) -> dict:
    """Read-only, bounded inventory of already mounted PNG art in generated/images.

    No new file writes, no arbitrary directory param, no HTTP image fetch.
    Allows discovery of actual filenames copied from the earlier image generator.
    """
    root = (media_root.resolve() / "images").resolve()
    if not root.is_dir():
        return {"root": "generated/images", "files": [], "error": "IMAGE_DIRECTORY_NOT_FOUND"}
    paths = []
    for base in (root, root / "multiplane-poc"):
        if not base.is_dir():
            continue
        for path in sorted(base.iterdir(), key=lambda p: p.name.casefold()):
            if not path.is_file() or path.is_symlink() or path.suffix.lower() != ".png":
                continue
            if path.stat().st_size > MAX_SOURCE_BYTES:
                continue
            paths.append(path)
    # Identify candidate original scene artwork, but include every PNG by
    # filename because a user's browser can rename downloads.
    clues = ("gothic", "cathedral", "lantern", "curtain", "ivy",
             "moon", "portal", "ruin", "courtyard", "statue",
             "castle", "imagegen", "image_gen")
    paths.sort(key=lambda p: (
        not any(clue in p.name.lower() for clue in clues),
        p.name.casefold(),
    ))
    records = []
    for path in paths[:120]:
        try:
            with Image.open(path) as img:
                if img.format != "PNG":
                    continue
                mode, width, height = img.mode, *img.size
                rgba = img.convert("RGBA")
                alpha = rgba.getchannel("A").resize((32, 32), Image.Resampling.NEAREST)
                bins = alpha.histogram()
                transparent = sum(bins[:16]) / (32*32)
                opaque = sum(bins[240:]) / (32*32)
                center_a = alpha.getpixel((16, 16))
                records.append({
                    "filename": str(path.relative_to(root).as_posix()),
                    "width": width, "height": height, "mode": mode,
                    "sizeBytes": path.stat().st_size,
                    "fractionTransparent": round(transparent, 3),
                    "fractionOpaque": round(opaque, 3),
                    "centerAlpha": center_a,
                    "sha256": image_digest(path),
                })
        except (OSError, ValueError):
            continue
    return {"root": "generated/images", "files": records, "count": len(records),
            "truncated": len(paths) > 120}


@router.get("/api/v1/media/multiplane-depth-travel/poc/image-inventory")
def multiplane_cinematic_image_inventory():
    return inspect_cinematic_image_inventory(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
