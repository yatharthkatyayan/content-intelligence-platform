"""V8: three COMPLETE owner image plates projected into a fixed XY multiplane world.

No crop/masking, extraction, redraw, sky colour estimation or video rendering.
Stage 0 = original complete sky illustration (sun/clouds remain baked in).
Stage 1 = complete mountain/scenic transparent PNG behind foreground terrain.
Stage 2 = complete owner meadow/path/treeline transparent PNG on front XY plane.

At camera (0,0,0), frame size is 1672x941 and the three identical reference
canvas bounds register pixel-for-pixel. Different Z values are backed by
different physical world width/height, so they still represent separate
multiplane objects, not one flattened output asset.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
from fastapi import HTTPException

from . import forest_approach_b_camera_v1 as v1
from .forest_v2_frame_zero_lock import _plane
from .forest_v2_reference_alignment import (
    REF_SIZE, REF_PIXEL_SHA, file_sha, locate_reference, pixel_sha, _immutable,
)

ROOT_REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/v8-complete-three-plane-r2")
VERSION = "FOREST_V8_THREE_COMPLETE_ORIGINAL_OWNER_ASSETS_MULTIPLANE_R2"
CAMERA = v1.Camera(0.0, 0.0, 0.0)
# Only these three source asset identities are permitted. The root original
# images are tried first; the previously SHA-verified installed copies are
# safe identical fallbacks. No discovery of arbitrary related scene assets.
LAYERS = (
    {
        "id": "sky_complete", "name": "sky", "z": 1000.0,
        "offsetPx": [-16.0, -40.0], "scaleXY": [1.10, 1.20],
        "asset": "ChatGPT Image Oct 26, 2026, 04_53_27 PM.png",
        "sha256": "240bc9d9653663705a46efe464788bb295df9fbb5e3a88775450fbae32644b1d",
        "installed": "images/scene-packs/pastoral-forest/approach-b-png-v1/source-png/sky_sun_clouds.png",
        "mode": "RGB",
    },
    {
        "id": "mountains_complete", "name": "mountains", "z": 38.0,
        "offsetPx": [-70.0, 35.0], "scaleXY": [0.90, 1.0],
        "asset": "ChatGPT Image Oct 26, 2026, 11_01_50 PM.png",
        "sha256": "34596dffb4282b9905025b61a706b91da59e3bac3f5be3922cd0cdf4d147eb94",
        "installed": "images/scene-packs/pastoral-forest/approach-b-v2/source-generated/mountains_far_complete_v2.png",
        "mode": "RGBA",
    },
    {
        "id": "meadow_complete", "name": "meadow", "z": 14.0,
        "offsetPx": [0.0, 235.0], "scaleXY": [1.0, 1.0],
        "asset": "ChatGPT Image Oct 26, 2026, 11_01_45 PM.png",
        "sha256": "5c6ae7ee4229e588829b4f2a6d10966e0c6ade5a73139419930c61ee806445bc",
        "installed": "images/scene-packs/pastoral-forest/approach-b-v2/source-generated/forest_mid_complete_v2.png",
        "mode": "RGBA",
    },
)


def _png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _load(root: Path, spec: dict) -> tuple[Image.Image, Path]:
    candidates = [
        root / "images" / spec["asset"],
        root / spec["installed"],
    ]
    for path in candidates:
        if path.is_symlink() or not path.is_file():
            continue
        if path.stat().st_size > 15_000_000 or file_sha(path) != spec["sha256"]:
            continue
        with Image.open(path) as src:
            if src.format != "PNG" or src.size != REF_SIZE or src.mode != spec["mode"]:
                raise ValueError("Unexpected original asset image properties: " + spec["id"])
            im = src.convert("RGBA")
        if spec["id"] == "sky_complete" and im.getchannel("A").getextrema() != (255, 255):
            raise ValueError("Sky must be a fully opaque complete background")
        if spec["id"] != "sky_complete" and im.getchannel("A").getextrema()[0] != 0:
            raise ValueError("Foreground scenic cutout must retain transparent area")
        return im, path
    raise ValueError("Exact source cutout absent from Windows images: " + spec["asset"])


def prop_z_factor(z: float) -> float:
    return z / v1.FOCAL_REF


def _build(root: Path):
    root = root.resolve()
    layers = []
    accumulated = Image.new("RGBA", REF_SIZE, (0, 0, 0, 0))
    stages = []
    for spec in LAYERS:
        image, path = _load(root, spec)
        original_prop = _plane(spec["id"], image, spec["z"])
        dx, dy = spec["offsetPx"]
        sx, sy = spec["scaleXY"]
        prop = v1.Prop(
            original_prop.id, original_prop.asset, original_prop.z,
            dx * prop_z_factor(spec["z"]),
            -dy * prop_z_factor(spec["z"]),
            original_prop.width * sx, original_prop.height * sy, image,
        )
        if abs(prop.z - spec["z"]) > 1e-9 or sx <= 0 or sy <= 0:
            raise ValueError("Sky/mountain/meadow XY depth projection mismatch")
        # This is the actual same 2.5-D quad projector used in the V2 scene
        # renderer; world dimensions compensate Z to preserve initial view.
        v1._composite_quad(accumulated, prop.rgba, v1._vertical(prop), CAMERA, REF_SIZE)
        if accumulated.getextrema()[3][0] != 255:
            raise ValueError("Complete sky should cover the canvas at each step")
        layers.append({
            "id": spec["id"], "name": spec["name"],
            "assetName": spec["asset"], "sourceFileSHA256": file_sha(path),
            "sourceRelativePath": str(path.relative_to(root)).replace("\\", "/"),
            "originalPNGUnmodified": True, "referenceSourceSize": list(REF_SIZE),
            "initialReferenceOffsetPx": list(spec["offsetPx"]),
            "initialReferenceScaleXY": list(spec["scaleXY"]),
            "x": prop.x, "y": prop.y, "z": prop.z,
            "physicalWidth": prop.width, "physicalHeight": prop.height,
            "orientation": "WORLD_XY_CAMERA_FACING", "pixelCanvas": list(REF_SIZE),
        })
        stages.append(accumulated.convert("RGB").copy())
    return stages, layers


def _reference(root: Path):
    _, path = locate_reference(root)
    if path is None or path.is_symlink():
        raise ValueError("Pinned original frame for composition comparison unavailable")
    with Image.open(path) as original:
        if original.size != REF_SIZE or pixel_sha(original) != REF_PIXEL_SHA:
            raise ValueError("Original forest reference fingerprint mismatch")
        return original.convert("RGB"), path


def _comparison(original: Image.Image, rendered: Image.Image) -> Image.Image:
    w, h = REF_SIZE
    out = Image.new("RGB", (2 * w, h + 52), (242, 244, 246))
    out.paste(original, (0, 52))
    out.paste(rendered, (w, 52))
    draw = ImageDraw.Draw(out)
    draw.text((14, 16), "ORIGINAL FOREST IMAGE (TARGET)", fill=(12, 28, 43))
    draw.text((w+14, 16), "V8 THREE COMPLETE XY SCENERY PLANES (NO FOREGROUND PROPS)", fill=(12, 28, 43))
    return out


def render(root: Path) -> dict:
    root = root.resolve()
    stages, layers = _build(root)
    original, original_path = _reference(root)
    base = root / ROOT_REL
    files = {
        "00-sky-only.png": _png(stages[0]),
        "01-sky-plus-mountains.png": _png(stages[1]),
        "02-sky-mountains-meadow-opening.png": _png(stages[2]),
        "03-original-vs-composite.png": _png(_comparison(original, stages[2])),
    }
    for name, data in files.items():
        _immutable(base / name, data)
    hashes = {key: hashlib.sha256(data).hexdigest() for key, data in files.items()}
    record = {
        "schema": VERSION, "status": "THREE_COMPLETE_MULTIPLANE_PREVIEW_READY_FOR_OWNER_REVIEW",
        "sourceArtworkRegenerated": False, "cutoutPixelModification": False,
        "referencePixelSHA256": REF_PIXEL_SHA, "referenceFileSHA256": file_sha(original_path),
        "canvasSize": list(REF_SIZE), "cameraXYZ": [0, 0, 0],
        "cameraYawPitchRoll": [0, 0, 0], "layers": layers,
        "noBoyOrForegroundHeroProps": True, "noCameraMotion": True,
        "noVideo": True, "ownerVisuallyApproved": False, "outputs": hashes,
        "relativeFolder": ROOT_REL.as_posix(),
    }
    data = (json.dumps(record, sort_keys=True, indent=2) + "\n").encode("utf8")
    _immutable(base / "world-multiplane-manifest.json", data)
    return {"status": record["status"], "scope": "SKY_MOUNTAIN_MEADOW",
            "layers": 3, "cameraXYZ": record["cameraXYZ"],
            "sourceArtworkRegenerated": False,
            "openingSHA256": hashes["02-sky-mountains-meadow-opening.png"],
            "comparisonSHA256": hashes["03-original-vs-composite.png"],
            "manifestSHA256": hashlib.sha256(data).hexdigest(),
            "relativeFolder": record["relativeFolder"],
            "savedWorldTransforms": layers, "ownerVisuallyApproved": False, "videoRendered": False}


def inspect(root: Path, view: str) -> dict:
    names = {
        "sky": "00-sky-only.png",
        "mountains": "01-sky-plus-mountains.png",
        "opening": "02-sky-mountains-meadow-opening.png",
        "comparison": "03-original-vs-composite.png",
    }
    if view not in names:
        raise ValueError("Only sky, mountains, opening and comparison are supported")
    base = root.resolve() / ROOT_REL
    manifest = json.loads((base / "world-multiplane-manifest.json").read_text("utf8"))
    if manifest["schema"] != VERSION:
        raise ValueError("Wrong immutable V8 multiplane preview schema")
    name = names[view]
    p = base / name
    if p.is_symlink() or file_sha(p) != manifest["outputs"][name]:
        raise ValueError("V8 multiplane preview changed since render")
    with Image.open(p) as source:
        sample = source.convert("RGB")
        sample.thumbnail((940, 285) if view == "comparison" else (870, 490),
                         Image.Resampling.LANCZOS)
        out = io.BytesIO()
        sample.save(out, "JPEG", quality=49, optimize=True)
    return {
        "status": "READY", "view": view,
        "nativePNGVerified": True, "fullResolutionSHA256": manifest["outputs"][name],
        "relativeFolder": manifest["relativeFolder"],
        "sampleBase64": base64.b64encode(out.getvalue()).decode("ascii"),
        "sampleMimeType": "image/jpeg", "ownerVisuallyApproved": False,
    }


def verify(root: Path) -> dict:
    base = root.resolve() / ROOT_REL
    record = json.loads((base / "world-multiplane-manifest.json").read_text("utf8"))
    if record.get("schema") != VERSION or record.get("referencePixelSHA256") != REF_PIXEL_SHA:
        raise ValueError("Expected fixed original and exactly three scene planes")
    if len(record["layers"]) != 3 or [l["z"] for l in record["layers"]] != [1000.0, 38.0, 14.0]:
        raise ValueError("Changed sky/mountain/meadow layer order or depth")
    for name, expected in record["outputs"].items():
        if file_sha(base / name) != expected:
            raise ValueError("Changed original-source scenic output: " + name)
    stages, current = _build(root)
    if current != record["layers"]:
        raise ValueError("Source image or world depth transforms changed")
    if hashlib.sha256(_png(stages[2])).hexdigest() != record["outputs"]["02-sky-mountains-meadow-opening.png"]:
        raise ValueError("Camera-zero multiplane replay mismatch")
    return {"status": "V8_COMPLETE_3_PLANE_REPLAY_VERIFIED", "layers": 3,
            "cameraXYZ": [0, 0, 0], "ownerVisuallyApproved": False, "videoRendered": False}
