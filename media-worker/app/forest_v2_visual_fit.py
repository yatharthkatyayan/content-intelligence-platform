"""Reversible, qualitative Forest V2 visual fit experiments from gold-replay lock.

Not RGB optimization and not final approval. All cutouts remain fixed in world;
only their proposed starting XYZ/sizes may differ in *versioned* static variants.
Designed for owner-Windows rendering, not assistant-local video generation.
"""
from __future__ import annotations

import base64
from dataclasses import replace
import hashlib
import io
import json
import os
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw

from . import forest_approach_b_camera_v1 as v1
from . import forest_v2_scene_preview as v2
from . import forest_v2_source_faithful_gold as gold
from .forest_v2_reference_alignment import (
    REF_SIZE, REF_PIXEL_SHA, file_sha, locate_reference, _immutable,
)

router = APIRouter()
OUTPUT_REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/visual-fit-candidates")
GOLD_MANIFEST_SHA = "60749e2d3c475c661ad2f9157982cb98dbd43061e28048ea0cc3bf82ef5ec573"

# Source-informed *visual* proposals, not mathematical edge/MAE optimization.
# All shifts in pixels refer to the original 1672x941 camera-zero projection.
# The rocky group already has approximately correct illustration/coverage; do not
# change the right group merely to improve a metric.
PRESETS = {
    "tree-gentle": {
        "olive_left_frame": {"dxPx": -35, "dyPx": -4, "widthRatio": 1.12, "heightRatio": 1.03},
    },
    "tree-wide": {
        "olive_left_frame": {"dxPx": -45, "dyPx": -6, "widthRatio": 1.22, "heightRatio": 1.04},
    },
    "tree-rock": {
        "olive_left_frame": {"dxPx": -35, "dyPx": -4, "widthRatio": 1.12, "heightRatio": 1.03},
        "rock_cluster_left": {"dxPx": 20, "dyPx": 0, "widthRatio": 1.0, "heightRatio": 1.0},
    },
}
SCHEMA = "FOREST_V2_VISUAL_CLOSE_ENOUGH_CANDIDATES_V1"
MANIFEST = "visual-fit-candidates-v1.json"


def _gold_scene(root: Path) -> v2.Scene:
    """Reload the locked 10-object gold scene, including its genuine derived PNGs."""
    verified = gold.replay_saved_world(root)
    if verified["candidateManifestSHA256"] != GOLD_MANIFEST_SHA:
        raise ValueError("Golden parent scene manifest changed since Windows replay")
    meta = json.loads((root / gold.ASSET_FOLDER / "gold-reference-candidate-depth-world-v1.json").read_text("utf8"))
    scene = v2.load_scene(root)
    gold_by_id = {item["id"]: item for item in meta["referenceDerivedCutouts"]}
    objects = []
    for old in scene.objects:
        p = meta["objects"][old.id]
        rgba = old.rgba
        if old.id in gold_by_id:
            cut = gold_by_id[old.id]
            asset = root / gold.ASSET_FOLDER / Path(cut["relativePath"]).name
            if asset.is_symlink() or file_sha(asset) != cut["fileSHA256"]:
                raise ValueError("Golden tree source cutout checksum changed")
            with Image.open(asset) as src:
                rgba = src.convert("RGBA")
        objects.append(v1.Prop(old.id, p["sourceAsset"], float(p["z"]), float(p["x"]), float(p["y"]),
                               float(p["width"]), float(p["height"]), rgba))
    return replace(scene, objects=tuple(objects))


def _adjust(p: v1.Prop, instruction: dict) -> v1.Prop:
    if instruction["widthRatio"] < 0.9 or instruction["widthRatio"] > 1.25:
        raise ValueError("Visual fit width must be bounded")
    if instruction["heightRatio"] < 0.9 or instruction["heightRatio"] > 1.10:
        raise ValueError("Visual fit height must be bounded")
    if max(abs(instruction["dxPx"]), abs(instruction["dyPx"])) > 55:
        raise ValueError("Visual fit translation must be bounded")
    return v1.Prop(p.id, p.asset, p.z,
                   p.x + instruction["dxPx"] * p.z / v1.FOCAL_REF,
                   p.y - instruction["dyPx"] * p.z / v1.FOCAL_REF,
                   p.width * instruction["widthRatio"],
                   p.height * instruction["heightRatio"], p.rgba)


def _propose_scene(base: v2.Scene, preset: str) -> v2.Scene:
    if preset not in PRESETS:
        raise ValueError("Unknown pinned visual proposal")
    adjustments = PRESETS[preset]
    objects = tuple(_adjust(p, adjustments[p.id]) if p.id in adjustments else p for p in base.objects)
    return replace(base, objects=objects)


def _props(scene: v2.Scene) -> dict:
    return {p.id: {"x": p.x, "y": p.y, "z": p.z,
                   "width": p.width, "height": p.height,
                   "sourceAsset": p.asset} for p in (scene.far, scene.mid, *scene.objects)}


def _png_bytes(image: Image.Image) -> bytes:
    out = io.BytesIO()
    image.save(out, format="PNG", optimize=True)
    return out.getvalue()


def _compare(reference: Image.Image, rendered: Image.Image, name: str) -> Image.Image:
    """Side-by-side *visual* comparison, without misleading error heatmaps."""
    w, h = reference.size
    sheet = Image.new("RGB", (2*w, h+40), "white")
    sheet.paste(reference, (0, 40))
    sheet.paste(rendered, (w, 40))
    d = ImageDraw.Draw(sheet)
    d.text((12, 13), "ORIGINAL ILLUSTRATION", fill=(10, 10, 10))
    d.text((w+12, 13), "VISUAL-FIT EXPERIMENT: " + name, fill=(10, 10, 10))
    return sheet


def propose(root: Path) -> dict:
    root = root.resolve()
    baseline = _gold_scene(root)   # verifies bitwise deterministic gold-frame reconstruction
    _, reference_path = locate_reference(root)
    if reference_path is None:
        raise ValueError("Original pinned 1672x941 illustration missing")
    with Image.open(reference_path) as im:
        reference = im.convert("RGB")
    if reference.size != REF_SIZE:
        raise ValueError("Original reference size changed")
    dest = root / OUTPUT_REL
    expected = set(_props(baseline))
    baseline_png = _png_bytes(v2.frame(baseline, 0, REF_SIZE))
    candidates = {}
    for name in PRESETS:
        proposal = _propose_scene(baseline, name)
        items = _props(proposal)
        if set(items) != expected or len(items) != 10:
            raise ValueError("Proposal must retain exactly ten source world objects")
        for key in items:
            if items[key]["z"] != _props(baseline)[key]["z"]:
                raise ValueError("A fixed scene object depth was changed")
        still = v2.frame(proposal, 0.0, REF_SIZE)
        still_name = "visual-fit-" + name + "-opening.png"
        compare_name = "visual-fit-" + name + "-side-by-side.png"
        raw = _png_bytes(still)
        side = _png_bytes(_compare(reference, still, name))
        _immutable(dest / still_name, raw)
        _immutable(dest / compare_name, side)
        candidates[name] = {
            "changesRelativeToGold": PRESETS[name],
            "worldProps": items,
            "openingPNG": still_name,
            "openingSHA256": hashlib.sha256(raw).hexdigest(),
            "sideBySidePNG": compare_name,
            "sideBySideSHA256": hashlib.sha256(side).hexdigest(),
            "artistApproved": False,
        }
    record = {
        "schema": SCHEMA,
        "status": "VISUAL_PREVIEW_AWAITING_OWNER_SELECTION",
        "referencePixelSHA256": REF_PIXEL_SHA,
        "goldParentManifestSHA256": GOLD_MANIFEST_SHA,
        "goldParentOpeningSHA256": hashlib.sha256(baseline_png).hexdigest(),
        "camera": json.loads((root / gold.ASSET_FOLDER / "gold-reference-candidate-depth-world-v1.json").read_text("utf8"))["camera"],
        "objective": "Similar overall composition; no RGB MAE or pixel-perfect approval gate",
        "candidateCount": len(candidates),
        "candidates": candidates,
        "goldCandidateUnmodified": True,
        "artisticApproved": False,
        "videoRendered": False,
    }
    document = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode("utf8")
    _immutable(dest / MANIFEST, document)
    return {"status": record["status"], "candidateCount": len(candidates),
            "variations": sorted(candidates), "goldParentOpeningSHA256": record["goldParentOpeningSHA256"],
            "manifestSHA256": hashlib.sha256(document).hexdigest(),
            "relativeFolder": str(OUTPUT_REL).replace("\\", "/"),
            "allDepthsHeldFixed": True, "artisticApproved": False, "videoRendered": False}


def replay_verify(root: Path) -> dict:
    root = root.resolve()
    record = json.loads((root / OUTPUT_REL / MANIFEST).read_text("utf8"))
    if (record["schema"] != SCHEMA or record["referencePixelSHA256"] != REF_PIXEL_SHA
            or record["goldParentManifestSHA256"] != GOLD_MANIFEST_SHA
            or record["artisticApproved"] or record["videoRendered"]):
        raise ValueError("Unrecognized visual-fit experiment/incorrect approval state")
    baseline = _gold_scene(root)
    baseline_sha = hashlib.sha256(_png_bytes(v2.frame(baseline, 0, REF_SIZE))).hexdigest()
    if baseline_sha != record["goldParentOpeningSHA256"]:
        raise ValueError("Locked gold scene baseline changed")
    if set(record["candidates"]) != set(PRESETS):
        raise ValueError("Missing candidate variant")
    for name in PRESETS:
        candidate = record["candidates"][name]
        scene = _propose_scene(baseline, name)
        if _props(scene) != candidate["worldProps"]:
            raise ValueError("Stored world coordinates differ: " + name)
        b = _png_bytes(v2.frame(scene, 0, REF_SIZE))
        if hashlib.sha256(b).hexdigest() != candidate["openingSHA256"]:
            raise ValueError("Visual variant failed independent pixel-replay: " + name)
        if file_sha(root / OUTPUT_REL / candidate["openingPNG"]) != candidate["openingSHA256"]:
            raise ValueError("Stored candidate opening changed")
    return {"status": "VISUAL_FIT_REPLAY_VERIFIED", "candidatesVerified": len(PRESETS),
            "allTenObjectDepthsPreserved": True, "goldSourceUnmodified": True,
            "artisticApproved": False, "videoRendered": False}


def inspect(root: Path, name: str) -> dict:
    if name not in PRESETS:
        raise ValueError("Unknown pinned visual fit preview")
    dest = root.resolve() / OUTPUT_REL
    record = json.loads((dest / MANIFEST).read_text("utf8"))
    data = record["candidates"][name]
    path = dest / data["sideBySidePNG"]
    if path.is_symlink() or file_sha(path) != data["sideBySideSHA256"]:
        raise ValueError("Candidate side-by-side art changed")
    with Image.open(path) as im:
        sample = im.convert("RGB")
        sample.thumbnail((720, 220), Image.Resampling.LANCZOS)
        out = io.BytesIO()
        sample.save(out, format="JPEG", quality=47, optimize=True)
    return {"status": "READY", "variant": name,
            "sourceComparisonSHA256": data["sideBySideSHA256"],
            "originalOpeningSHA256": record["goldParentOpeningSHA256"],
            "sampleBase64": base64.b64encode(out.getvalue()).decode("ascii"),
            "sampleMimeType": "image/jpeg", "artisticApproved": False}


@router.post("/api/v1/media/forest-approach-b-v2/visual-fit-propose")
def propose_route():
    try:
        return propose(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, KeyError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/visual-fit-replay-verify")
def replay_route():
    try:
        return replay_verify(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except (ValueError, KeyError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/visual-fit-inspect/{variant}")
def inspect_route(variant: str):
    try:
        return inspect(Path(os.getenv("MEDIA_ROOT", "/app/generated")), variant)
    except (ValueError, KeyError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
