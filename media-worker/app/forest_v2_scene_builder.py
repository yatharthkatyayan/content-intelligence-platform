"""V2 scenic plate builder: preserve approved painted silhouette, complete its base.

Original nine asset files remain byte-for-byte untouched. The three separately
owner-generated 1672x941 images are source-pinned and only used as underpainting
and real horizontal terrain. No placeholder gradients or flat colors.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image

from .forest_v2_scenic_assets import verified_installed, RELATIVE as INPUT_REL
from .forest_png_scene_assets import verify_installed as verify_original

OLD_REL = Path("images/scene-packs/pastoral-forest/approach-b-png-v1/source-png")
OUTPUT_REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/derived")
SCENIC_PAIRS = (
    ("mountains_hills_far.png", "mountains_far_complete_v2.png"),
    ("forest_treeline_midground.png", "forest_mid_complete_v2.png"),
)
GROUND_NAME = "terrain_underlay_complete_v2.png"


def _digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def scenic_underpaint(original: Image.Image, generated: Image.Image) -> Image.Image:
    """Keep every ORIGINAL source pixel where painted; complete below its ridge.

    The raw PNGs have the same full 1672x941 source canvas; preserve the
    per-column first painted pixel and its anti-aliased original boundary.
    The generated new candidate cannot shift the historical opening skyline.
    """
    a = np.asarray(original.convert("RGBA"), dtype=np.uint8).copy()
    b = np.asarray(generated.convert("RGBA"), dtype=np.uint8).copy()
    if a.shape != (941, 1672, 4) or b.shape != a.shape:
        raise ValueError("Forest scenic underpaint source dimensions mismatch")
    h, w = a.shape[:2]
    top = np.full(w, h, dtype=np.int32)
    for x in range(w):
        occupied = np.flatnonzero(a[:, x, 3] >= 64)
        if occupied.size:
            top[x] = int(occupied[0])
        else:
            # The original far/mid scenic plate can be EMPTY at the outer
            # columns. Use the new approved generated scenery to establish
            # the silhouette there rather than leaving a bottom sky hole.
            generated_coverage = np.flatnonzero(b[:, x, 3] >= 64)
            if not generated_coverage.size:
                raise ValueError("No painted scenic material in source or V2 backing column")
            top[x] = int(generated_coverage[0])
    # Use original nontransparent artwork verbatim. Synthetic pixels are only
    # complete painted regions underneath each source silhouette; do not
    # promote new generated peaks above original visible crest.
    below = np.arange(h, dtype=np.int32)[:, None] >= top[None, :]
    b[:, :, 3] = np.where(below, 255, 0).astype(np.uint8)
    underlying = Image.fromarray(b, "RGBA")
    return Image.alpha_composite(underlying, Image.fromarray(a, "RGBA"))


def prepare(root: Path) -> dict:
    root = root.resolve()
    if verify_original(root)["status"] != "READY":
        raise ValueError("Verified original nine PNG source pack unavailable")
    if verified_installed(root)["status"] != "READY":
        raise ValueError("Three generated V2 source images not installed or changed")
    out = root / OUTPUT_REL
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"schema": "FOREST_V2_COMPLETED_SCENIC_PLATES_V1",
                "sourcePolicy": "ORIGINAL_PNG_AS_ALPHA_FRONT_OVER_GENERATED_PAINT_BELOW",
                "derivedAssets": []}
    for old, new in SCENIC_PAIRS:
        src = root / OLD_REL / old
        art = root / INPUT_REL / new
        with Image.open(src) as original, Image.open(art) as generated:
            output = scenic_underpaint(original, generated)
            original_pixels = np.asarray(original.convert("RGBA"))
            result_pixels = np.asarray(output)
            opaque = original_pixels[:, :, 3] == 255
            if not np.array_equal(original_pixels[opaque], result_pixels[opaque]):
                raise ValueError("Original opaque source artwork shifted")
            # Mid/far may be transparent above skyline but not BELOW it.
            bottom_alpha = np.asarray(output.getchannel("A"))[-1, :]
            if int(np.min(bottom_alpha)) != 255:
                raise ValueError("V2 scenic plate has bottom-edge gaps")
            b = io.BytesIO()
            output.save(b, format="PNG", compress_level=6)
        dest = out / new
        raw = b.getvalue()
        if dest.exists() or dest.is_symlink():
            if dest.is_symlink() or _digest(dest.read_bytes()) != _digest(raw):
                raise FileExistsError("Refusing to modify derived scene plate: " + new)
            status = "REUSED_IDENTICAL"
        else:
            with dest.open("xb") as f:
                f.write(raw)
            status = "INSTALLED"
        manifest["derivedAssets"].append({
            "name": new, "fromOriginal": old, "originalSHA256": _digest(src.read_bytes()),
            "generatedSHA256": _digest(art.read_bytes()),
            "derivedSHA256": _digest(raw), "bytes": len(raw),
            "bottomEdgeOpaque": True, "originalOpaquePixelsPreserved": True,
            "immutableVerification": "VERIFIED"})
    ground_path = root / INPUT_REL / GROUND_NAME
    with Image.open(ground_path) as img:
        if img.mode != "RGB" or img.size != (1672, 941):
            raise ValueError("Terrain underlay must be 1672x941 fully opaque RGB")
    manifest["derivedAssets"].append({"name": GROUND_NAME,
         "generatedSHA256": _digest(ground_path.read_bytes()), "role": "OPAQUE_TERRAIN_UNDERLAY",
         "originalMeadowUnchanged": True, "bottomEdgeOpaque": True,
         "status": "REUSED_PIXEL_VERIFIED_SOURCE"})
    # Manifest emitted into the derived folder, no previous assets overwritten.
    receipt = out / "derived-assets-manifest.json"
    content = (json.dumps(manifest, indent=2) + "\n").encode("utf8")
    if receipt.exists():
        if receipt.read_bytes() != content:
            raise FileExistsError("Derived receipt differs from immutable former run")
    else:
        with receipt.open("xb") as f:
            f.write(content)
    return {"status": "READY", "sourceCount": 3,
            "originalUnmodifiedCount": 9, "completedScenicPlates": 2,
            "terrainUnderlayReady": True, "relativeFolder": str(OUTPUT_REL).replace("\\", "/"),
            "files": manifest["derivedAssets"], "artisticApproval": False,
            "videoRendered": False}
