"""V8: reference-registered SKY ONLY at the fixed forest opening camera.

Derive the sky from the owner's SHA-pinned source illustration, retaining
original exposed sky, sun and cloud pixels. Only occluded sky is reconstructed.
DO NOT render mountains/trees/meadow/props/video or modify the camera.
V1–V7 source assets and snapshots remain immutable and addressable.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from fastapi import HTTPException

from .forest_v2_reference_alignment import (
    REF_SIZE, REF_PIXEL_SHA, file_sha, locate_reference, pixel_sha, _immutable,
)
from .forest_v2_frame_zero_lock import _plane
from .forest_v2_scenery_frame_zero import _foreground_mask

REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/sky-only-reference-v8-r2")
VERSION = "FOREST_V8_SOURCE_FAITHFUL_SKY_ONLY_XY_CARD_R2"
Z = 1000.0


def _png(image: Image.Image) -> bytes:
    out = io.BytesIO()
    image.save(out, format="PNG", optimize=True)
    return out.getvalue()


def sky_from_source(original: Image.Image, exclusion: np.ndarray) -> Image.Image:
    """Keep actual visible owner-artwork sky/sun/cloud and fill concealed sky.

    The V7 underpaint pipeline estimated sky colours correctly only near the
    top and then superimposed opaque mountain cards. This independent plate
    NEVER imports mountain, forest, terrain or any existing provisional sky
    cutout. In V8 every non-original pixel is clear sky, so no dark band,
    tree ghost, mountain silhouette or foreground artwork can enter the sky.
    """
    source = np.asarray(original.convert("RGB"), dtype=np.uint8)
    if source.shape != (REF_SIZE[1], REF_SIZE[0], 3):
        raise ValueError("Expected original 1672x941 owner illustration")
    if exclusion.shape != source.shape[:2]:
        raise ValueError("Foreground exclusion must share native pixel coordinates")
    rgb = source.astype(np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    yy = np.arange(REF_SIZE[1], dtype=np.int32)[:, None]

    # Clear *blue* sky examples only from verified original upper rows. Never
    # sample lower blue-green mountains (source of the earlier V6 dark band).
    upper = (yy < 270) & (exclusion == 0)
    blue_sky = ((b >= r + 9) & (g >= r + 5)
                & (r >= 145) & (r <= 215) & (b >= 188))
    samples = upper & blue_sky
    rows = []
    for y in range(270):
        row = rgb[y, samples[y]]
        if len(row) >= 24:
            rows.append((y, np.median(row, axis=0)))
    if len(rows) < 35:
        raise ValueError("Cannot verify real exposed owner-source sky colours")
    ys = np.asarray([p[0] for p in rows], dtype=np.float32)
    vals = np.asarray([p[1] for p in rows], dtype=np.float32)
    target_y = np.arange(REF_SIZE[1], dtype=np.float32)
    # Vertical interpolation only; the sky beyond the actual exposed source
    # retains its last valid clean sky colour until later distant layers occlude.
    per_row = np.stack(
        [np.interp(target_y, ys, vals[:, channel]) for channel in range(3)],
        axis=-1,
    )
    per_row = cv2.GaussianBlur(per_row[:, None, :].astype(np.float32),
                               (1, 31), 0)[:, 0, :]
    filled = np.broadcast_to(per_row[:, None, :], rgb.shape).copy()

    # V8 first Windows preview exposed a pale leaf fragment and mountain-
    # shaped ghost: a broad colour classifier admitted foreground ochre and
    # lower blue-teal mountain pixels. Do not take ANY source pixels below
    # 270 just because their colour resembles sky. Instead preserve blue sky
    # only in confirmed upper rows and preserve exact original cream pixels
    # solely within the sun/cloud footprints identified from the reference.
    # This also recovers the top-left cloud from V8 R1's overly wide exclusion.
    cloud_footprints = (
        (570, 45, 930, 155),    # upper-left cloud behind large left tree
        (338, 237, 592, 315),   # left small horizon cloud
        (875, 205, 1235, 273), # middle-right cloud
        (1310, 125, 1672, 227),# upper-right cloud behind right pine
        (772, 332, 910, 376),  # thin low central cloud
        (1438, 326, 1590, 375),# tiny right cloud, mostly hidden by pine
        (1188, 50, 1340, 199), # sun disc (exact original circle + rim)
    )
    cream_region = np.zeros(source.shape[:2], dtype=bool)
    for x0, y0, x1, y1 in cloud_footprints:
        cream_region[y0:y1, x0:x1] = True
    exposed_cream = ((r >= 205) & (g >= 190) & (b >= 165)
                     & (r >= g - 2))
    # Cloud/sun source pixels can be preserved inside the broad subject
    # exclusion because colour+region disambiguates actual cream from trees.
    exact_upper_blue = (yy < 270) & (exclusion == 0) & blue_sky
    preserve = exact_upper_blue | (cream_region & exposed_cream)
    filled[preserve] = rgb[preserve]

    # No opaque green scenic slabs or original foreground source pixels.
    return Image.fromarray(np.clip(np.rint(filled), 0, 255).astype(np.uint8),
                           "RGB").convert("RGBA")


def _source(root: Path) -> tuple[Image.Image, Path]:
    _, source = locate_reference(root.resolve())
    if source is None or source.is_symlink():
        raise ValueError("Exact original forest reference missing on Windows")
    with Image.open(source) as image:
        if image.size != REF_SIZE or pixel_sha(image) != REF_PIXEL_SHA:
            raise ValueError("Forest reference pixel fingerprint mismatch")
        return image.convert("RGB"), source


def _build(root: Path):
    original, path = _source(root)
    excluded = _foreground_mask()
    sky = sky_from_source(original, excluded)
    if sky.size != REF_SIZE or sky.getextrema()[3] != (255, 255):
        raise ValueError("V8 sky failed full-frame opaque coverage")
    prop = _plane("sky", sky, Z)
    if (prop.x, prop.y, prop.z) != (0, 0, Z):
        raise ValueError("V8 must keep original world XY sky plane and Z=1000")
    return original, sky, prop, excluded, path


def _comparison(original: Image.Image, sky: Image.Image) -> Image.Image:
    w, h = REF_SIZE
    out = Image.new("RGB", (w * 2, h + 50), (245, 246, 247))
    out.paste(original, (0, 50))
    out.paste(sky.convert("RGB"), (w, 50))
    pen = ImageDraw.Draw(out)
    pen.text((18, 17), "ORIGINAL ILLUSTRATION — SKY REFERENCE", fill=(19, 31, 40))
    pen.text((w + 18, 17),
             "V8 SKY ONLY — ALL OTHER SCENERY/FOREGROUND NOT SHOWN",
             fill=(19, 31, 40))
    return out


def render(root: Path) -> dict:
    root = root.resolve()
    original, sky, prop, excluded, path = _build(root)
    files = {
        "00-sky-xy-cutout.png": _png(sky),
        "sky-only-opening.png": _png(sky),
        "sky-vs-original.png": _png(_comparison(original, sky)),
        "sky-source-visible-mask.png": _png(
            Image.fromarray(255 - excluded, "L")),
    }
    base = root / REL
    for name, data in files.items():
        _immutable(base / name, data)
    checksums = {name: hashlib.sha256(data).hexdigest()
                 for name, data in files.items()}
    report = {
        "schema": VERSION,
        "status": "V8_SKY_ONLY_READY_FOR_OWNER_VISUAL_REVIEW",
        "scope": "SKY_ONLY", "artisticApproved": False,
        "referencePixelSHA256": REF_PIXEL_SHA,
        "referenceFileSHA256": file_sha(path),
        "referenceSize": list(REF_SIZE),
        "cameraXYZ": [0, 0, 0], "cameraYawPitchRoll": [0, 0, 0],
        "noForegroundProps": True, "noOtherScenery": True,
        "noCameraMotion": True, "videoRendered": False,
        "skyZ": prop.z, "skyWorldX": prop.x, "skyWorldY": prop.y,
        "skyWorldWidth": prop.width, "skyWorldHeight": prop.height,
        "skyXYCameraFacing": True,
        "sourcePolicy": "EXACT_VISIBLE_SOURCE_SKY_CLOUDS_SUN_PLUS_CLEAN_SOURCE_SAMPLED_OCCLUDED_SKY",
        "outputs": checksums,
        "relativeFolder": str(REL).replace("\\", "/"),
    }
    manifest = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf8")
    _immutable(base / "sky-only-manifest.json", manifest)
    return {"status": report["status"], "scope": "SKY_ONLY", "layers": 1,
            "skyZ": prop.z, "referenceSize": list(REF_SIZE),
            "openingSHA256": checksums["sky-only-opening.png"],
            "comparisonSHA256": checksums["sky-vs-original.png"],
            "manifestSHA256": hashlib.sha256(manifest).hexdigest(),
            "relativeFolder": report["relativeFolder"],
            "artisticApproved": False, "videoRendered": False}


def inspect(root: Path, view: str) -> dict:
    names = {"opening": "sky-only-opening.png",
             "comparison": "sky-vs-original.png",
             "source-mask": "sky-source-visible-mask.png"}
    if view not in names:
        raise ValueError("Unknown V8 sky-only view")
    base = root.resolve() / REL
    report = json.loads((base / "sky-only-manifest.json").read_text("utf8"))
    if report["schema"] != VERSION:
        raise ValueError("Wrong sky version")
    name = names[view]
    path = base / name
    if path.is_symlink() or file_sha(path) != report["outputs"][name]:
        raise ValueError("V8 original sky image changed on disk")
    with Image.open(path) as source:
        preview = source.convert("RGB")
        preview.thumbnail((1200, 480) if view == "comparison" else (950, 535),
                          Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        preview.save(buffer, "JPEG", quality=74, optimize=True)
    return {"status": "READY", "view": view, "scope": "SKY_ONLY",
            "sourcePNGVerified": True,
            "fullResolutionSHA256": report["outputs"][name],
            "relativeFolder": report["relativeFolder"],
            "sampleBase64": base64.b64encode(buffer.getvalue()).decode("ascii"),
            "sampleMimeType": "image/jpeg", "artistApproved": False}


def verify(root: Path) -> dict:
    base = root.resolve() / REL
    report = json.loads((base / "sky-only-manifest.json").read_text("utf8"))
    if (report["schema"] != VERSION
            or report["referencePixelSHA256"] != REF_PIXEL_SHA
            or report["scope"] != "SKY_ONLY"):
        raise ValueError("Wrong original or not a V8 sky-only render")
    for name, expected in report["outputs"].items():
        if file_sha(base / name) != expected:
            raise ValueError("Changed sky file: " + name)
    _, sky, prop, _, _ = _build(root)
    if hashlib.sha256(_png(sky)).hexdigest() != report["outputs"]["sky-only-opening.png"]:
        raise ValueError("V8 sky is not reproducible from original")
    if prop.z != Z:
        raise ValueError("V8 sky Z unexpectedly moved")
    return {"status": "V8_SKY_ONLY_REPLAY_VERIFIED", "scope": "SKY_ONLY",
            "layers": 1, "skyZ": Z, "artisticApproved": False,
            "videoRendered": False}


# New owner instruction: source-verified three COMPLETE existing scenery assets.
# Maintain the rejected V8 R2 methods above as historical code, while the
# already-deployed route entrypoints serve the owner-authorized V8 composite.
from . import forest_v8_complete_three_plane as _complete_three_plane

render = _complete_three_plane.render
inspect = _complete_three_plane.inspect
verify = _complete_three_plane.verify
