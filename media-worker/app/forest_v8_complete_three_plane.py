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

ROOT_REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/v8-complete-three-plane-r3")
VERSION = "FOREST_V8_THREE_COMPLETE_ORIGINAL_OWNER_ASSETS_MULTIPLANE_R3"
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
        "offsetPx": [-70.0, 35.0], "scaleXY": [1.12, 1.0],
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


# V8 R4 foreground pose data. Reuses the APPROVED, unmodified R3 PNG and
# the existing pinhole world-XY quad renderer. Only these two SHA-pinned
# locally installed illustrated rocks are admissible. Later coordinate
# changes are caller data; the worker need not be rebuilt or redeployed.
import re as _re

APPROVED_R3_PNG = "02-sky-mountains-meadow-opening.png"
APPROVED_R3_SHA = "e99ede3c396d54cc2e2b19101ec1b31431658e8e3f142ebb002e66089613afa7"
ROCKS = {
    "rocks_left": {
        "name": "ChatGPT Image Oct 26, 2026, 02_48_42 PM.png",
        "sha": "bdc3cf93523ba479826d3c7a0648b5970cca78c8836d2736ed0da5afcb8b626c",
    },
    "rocks_right": {
        "name": "ChatGPT Image Oct 26, 2026, 02_48_34 PM.png",
        "sha": "bfe7f42697b68cbee7a887dc41f898b0183c346ebce99ef11c809358a2971877",
    },
}
ROCK_DIR = Path("images/scene-packs/pastoral-forest/approach-b-v2/v8-foreground-poses")
ROCK_SCHEMA = "V8_APPROVED_R3_PLUS_2_COMPLETE_ROCK_XY_PROPS_V1"


def _rock_revision(value):
    if not isinstance(value, str) or not _re.fullmatch(r"r4-[a-z0-9-]{1,38}", value):
        raise ValueError("Rock revision must be a short r4-... slug")
    return value


def _rock_source(root: Path, spec: dict):
    p = root / "images" / spec["name"]
    if p.is_symlink() or not p.is_file() or p.stat().st_size > 12000000 or file_sha(p) != spec["sha"]:
        raise ValueError("Missing or altered original rock PNG: " + spec["name"])
    with Image.open(p) as source:
        if source.format != "PNG" or source.mode != "RGBA" or source.size != (1448, 1086):
            raise ValueError("Original rock dimensions/mode differ from verified Windows image")
        image = source.copy()
    if image.getchannel("A").getextrema() != (0, 255):
        raise ValueError("Rock source must retain original transparency")
    return image


def _poses_to_world(root: Path, placements: list):
    if not isinstance(placements, list) or len(placements) != 2:
        raise ValueError("Require exactly two original rock pose records")
    seen = set()
    world = []
    for p in placements:
        if not isinstance(p, dict) or set(p) != {"id", "screenX", "screenY", "scale", "z"}:
            raise ValueError("Each rock must contain id, screenX, screenY, scale, z")
        id = p["id"]
        if not isinstance(id, str) or id not in ROCKS or id in seen:
            raise ValueError("Rocks must be exactly the left and right original assets")
        seen.add(id)
        for k in ("screenX", "screenY", "scale", "z"):
            if type(p[k]) not in (int, float) or not __import__("math").isfinite(p[k]):
                raise ValueError("Rock numeric pose parameters must be finite")
        left, top, scale, z = (float(p[k]) for k in ("screenX", "screenY", "scale", "z"))
        if not (-400 <= left <= 1600 and 100 <= top <= 1100 and 0.10 <= scale <= 0.95 and 0.5 <= z < 14.0):
            raise ValueError("Rock XY, scale or foreground Z outside bounded scene")
        im = _rock_source(root, ROCKS[id])
        wpx, hpx = im.width * scale, im.height * scale
        xpx, ypx = left + wpx / 2, top + hpx / 2
        f = v1.FOCAL_REF
        prop = v1.Prop(id, ROCKS[id]["name"], z,
                       (xpx - REF_SIZE[0] / 2) * z / f,
                       (REF_SIZE[1] / 2 - ypx) * z / f,
                       wpx * z / f, hpx * z / f, im)
        info = {
            "id": id, "sourceName": ROCKS[id]["name"],
            "sourceSHA256": ROCKS[id]["sha"],
            "screenLeftPx": left, "screenTopPx": top, "screenScale": scale,
            "worldXYZ": [prop.x, prop.y, prop.z],
            "worldWidthHeight": [prop.width, prop.height],
            "originalSourcePixelsUnchanged": True,
        }
        world.append((prop, info))
    if seen != set(ROCKS):
        raise ValueError("Both exact rocks required")
    # Foreground painter order: farther first, nearer last.
    return sorted(world, key=lambda item: item[0].z, reverse=True)


def _r3_canvas(root: Path):
    path = root / ROOT_REL / APPROVED_R3_PNG
    if path.is_symlink() or file_sha(path) != APPROVED_R3_SHA:
        raise ValueError("Approved V8 R3 background has changed or is unavailable")
    with Image.open(path) as image:
        if image.size != REF_SIZE:
            raise ValueError("Incorrect accepted background size")
        return image.convert("RGBA")


def _rock_stage(root: Path, placements: list):
    base = _r3_canvas(root)
    infos = []
    for p, record in _poses_to_world(root, placements):
        v1._composite_quad(base, p.rgba, v1._vertical(p), CAMERA, REF_SIZE)
        infos.append(record)
    return base.convert("RGB"), infos


def render_rock_poses(root: Path, payload: dict):
    if not isinstance(payload, dict) or set(payload) != {"revision", "rocks"}:
        raise ValueError("Expected revision plus rocks pose records only")
    rev = _rock_revision(payload["revision"])
    root = root.resolve()
    result, info = _rock_stage(root, payload["rocks"])
    name = "04-approved-r3-plus-rocks.png"
    data = _png(result)
    output = root / ROCK_DIR / rev
    _immutable(output / name, data)
    base = _r3_canvas(root).convert("RGB")
    compare = Image.new("RGB", (REF_SIZE[0] * 2, REF_SIZE[1]), "white")
    compare.paste(base, (0, 0))
    compare.paste(result, (REF_SIZE[0], 0))
    comparison_name = "05-before-after-rocks.png"
    compared = _png(compare)
    _immutable(output / comparison_name, compared)
    record = {
        "schema": ROCK_SCHEMA, "revision": rev,
        "originalApprovedR3SHA256": APPROVED_R3_SHA,
        "backgroundLayersRemainIdentical": True,
        "backgroundDepthZ": [1000, 38, 14],
        "cameraXYZ": [0, 0, 0],
        "outputPNG": name,
        "outputSHA256": hashlib.sha256(data).hexdigest(),
        "comparisonPNG": comparison_name,
        "comparisonSHA256": hashlib.sha256(compared).hexdigest(),
        "newForegroundLayers": info, "poseRequest": payload["rocks"],
        "originalAssetsUnmodified": True, "ownerArtisticApproval": False,
    }
    manifest = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode("utf-8")
    _immutable(output / "world-rock-poses.json", manifest)
    return {
        "status": "ROCK_POSES_RENDERED_WINDOWS_REVIEW_REQUIRED",
        "revision": rev, "layers": 5,
        "backgroundApprovedR3Unchanged": True,
        "outputSHA256": record["outputSHA256"],
        "relativeFolder": (ROCK_DIR / rev).as_posix(),
        "worldRocks": info, "ownerArtisticApproval": False,
    }


def inspect_rock_poses(root: Path, rev: str):
    rev = _rock_revision(rev)
    folder = root.resolve() / ROCK_DIR / rev
    record = json.loads((folder / "world-rock-poses.json").read_text("utf8"))
    if record.get("schema") != ROCK_SCHEMA or record.get("revision") != rev:
        raise ValueError("Wrong rock manifest")
    png = folder / record["outputPNG"]
    if png.is_symlink() or file_sha(png) != record["outputSHA256"]:
        raise ValueError("Rendered rock image does not match manifest")
    with Image.open(png) as original:
        preview = original.convert("RGB")
        preview.thumbnail((1040, 585), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        preview.save(buf, "JPEG", quality=66, optimize=True)
    return {
        "status": "READY", "revision": rev, "sourcePNGVerified": True,
        "outputSHA256": record["outputSHA256"],
        "relativeFolder": (ROCK_DIR / rev).as_posix(),
        "sampleBase64": base64.b64encode(buf.getvalue()).decode("ascii"),
        "sampleMimeType": "image/jpeg", "ownerArtisticApproval": False,
    }


def verify_rock_poses(root: Path, rev: str):
    rev = _rock_revision(rev)
    root = root.resolve()
    folder = root / ROCK_DIR / rev
    record = json.loads((folder / "world-rock-poses.json").read_text("utf8"))
    if record.get("schema") != ROCK_SCHEMA or record.get("originalApprovedR3SHA256") != APPROVED_R3_SHA:
        raise ValueError("Wrong R4 stage or background identity")
    actual, world = _rock_stage(root, record["poseRequest"])
    if world != record["newForegroundLayers"] or hashlib.sha256(_png(actual)).hexdigest() != record["outputSHA256"]:
        raise ValueError("R4 scene does not replay from immutable approved sources")
    for key, digest in [(record["outputPNG"],record["outputSHA256"]),
                        (record["comparisonPNG"],record["comparisonSHA256"])]:
        if file_sha(folder / key) != digest:
            raise ValueError("Rock output changed after render: " + key)
    return {"status": "V8_R4_TWO_ROCK_REPLAY_VERIFIED",
            "revision": rev, "backgroundApprovedR3Unchanged": True,
            "rocks": len(world), "outputSHA256": record["outputSHA256"],
            "ownerArtisticApproval": False}


# R5: one complete owner-supplied character, independently placed as a world
# XY quad. SHA-lock and replay the exact R4 five-layer parent: no new renderer.
BOY_ASSET = {
    "name": "ChatGPT Image Oct 26, 2026, 02_48_25 PM.png",
    "sha": "9377345afd8f5e30d671653446ee44ee36b1411b90818fd9297cdf428740182f",
    "size": (1086, 1448),
}
ROCKS_APPROVED_POSE = [
    {"id": "rocks_right", "screenX": -160, "screenY": 500, "scale": 0.55, "z": 2.2},
    {"id": "rocks_left", "screenX": 1120, "screenY": 477, "scale": 0.39, "z": 2.6},
]
R4_PARENT_REVISION = "r4-rocks-reference-fit-a3"
R4_PARENT_SHA = "0814b6d0932470fcbd30b14f999e0e59a053b00faa90601275e5fbe5dcec00e6"
BOY_ROOT_REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/v8-boy-poses")
BOY_SCHEMA = "FOREST_V8_R5_SOURCE_PINNED_SIX_INDEPENDENT_XY_PLANES"


def _boy_revision(revision: str) -> str:
    if not isinstance(revision, str) or not _re.fullmatch(r"r5-[a-z0-9-]{1,36}", revision):
        raise ValueError("Expected bounded r5-... scene revision")
    return revision


def _boy_world_quad(root: Path, placement: dict):
    if not isinstance(placement, dict) or set(placement) != {"screenX", "screenY", "scaleX", "scaleY", "z"}:
        raise ValueError("Boy requires only screenX, screenY, scaleX, scaleY, z")
    from math import isfinite
    if any(type(x) not in (int, float) or not isfinite(x) for x in placement.values()):
        raise ValueError("Boy pose must be finite numbers")
    x0, y0 = float(placement["screenX"]), float(placement["screenY"])
    sx, sy, z = float(placement["scaleX"]), float(placement["scaleY"]), float(placement["z"])
    if not (100 <= x0 <= 1100 and 0 <= y0 <= 600 and .18 <= sx <= .8 and .18 <= sy <= .8 and 3.0 <= z < 14.0):
        raise ValueError("Boy initial-view coordinates outside authorized ranges")
    src = (root / "images" / BOY_ASSET["name"])
    if src.is_symlink() or not src.is_file() or file_sha(src) != BOY_ASSET["sha"]:
        raise ValueError("Source-pinned complete original boy PNG not present")
    with Image.open(src) as image:
        if image.format != "PNG" or image.mode != "RGBA" or image.size != BOY_ASSET["size"]:
            raise ValueError("Boy source is not exact RGBA 1086x1448")
        boy = image.copy()
    if boy.getchannel("A").getextrema() != (0, 255):
        raise ValueError("Boy transparent source alpha invalid")
    wpix, hpix = boy.width * sx, boy.height * sy
    f = v1.FOCAL_REF
    center_x, center_y = x0 + wpix/2, y0 + hpix/2
    prop = v1.Prop(
        "walking_boy_complete", BOY_ASSET["name"], z,
        (center_x - REF_SIZE[0]/2)*z/f,
        (REF_SIZE[1]/2 - center_y)*z/f,
        wpix*z/f, hpix*z/f, boy,
    )
    info = {
        "id": prop.id, "name": BOY_ASSET["name"], "sha256": BOY_ASSET["sha"],
        "screenX": x0, "screenY": y0, "scaleX": sx, "scaleY": sy,
        "worldXYZ": [prop.x, prop.y, prop.z],
        "worldWidthHeight": [prop.width, prop.height],
        "assetUnmodified": True,
    }
    return prop, info


def _boy_scene(root: Path, pose: dict):
    root = root.resolve()
    parent = root / ROCK_DIR / R4_PARENT_REVISION / "04-approved-r3-plus-rocks.png"
    if parent.is_symlink() or not parent.is_file() or file_sha(parent) != R4_PARENT_SHA:
        raise ValueError("Verified V8 R4 a3 parent file missing or modified")
    # Verify the parent is genuinely reproducible from original five planes,
    # not just a five-layer image with the expected name.
    parent_replay, original_rocks = _rock_stage(root, ROCKS_APPROVED_POSE)
    if hashlib.sha256(_png(parent_replay)).hexdigest() != R4_PARENT_SHA:
        raise ValueError("Approved sky/mountain/meadow/rock replay mismatch")
    boy, boy_info = _boy_world_quad(root, pose)
    out = _r3_canvas(root)
    layers = [(boy, boy_info)] + original_rocks
    # True painter order: deeper Z first; foreground rock overlays character
    # only when their cutout pixels overlap.
    for prop, _ in sorted(layers, key=lambda item: item[0].z, reverse=True):
        v1._composite_quad(out, prop.rgba, v1._vertical(prop), CAMERA, REF_SIZE)
    return out.convert("RGB"), boy_info, [info for _, info in original_rocks]


def render_boy_pose(root: Path, request: dict):
    if not isinstance(request, dict) or set(request) != {"revision", "boy"}:
        raise ValueError("Expected revision and boy placement only")
    revision = _boy_revision(request["revision"])
    root = root.resolve()
    image, boy_info, rocks = _boy_scene(root, request["boy"])
    data = _png(image)
    digest = hashlib.sha256(data).hexdigest()
    directory = root / BOY_ROOT_REL / revision
    name = "06-approved-r3-rocks-plus-boy.png"
    _immutable(directory / name, data)
    record = {
        "schema": BOY_SCHEMA, "revision": revision,
        "cameraXYZ": [0, 0, 0], "cameraYawPitchRoll": [0, 0, 0],
        "backgroundLayerZ": {"sky": 1000.0, "mountains": 38.0, "meadow": 14.0},
        "parentBackgroundSHA256": APPROVED_R3_SHA,
        "parentRocksRevision": R4_PARENT_REVISION,
        "parentRocksSHA256": R4_PARENT_SHA,
        "originalRockWorldPoses": rocks,
        "boy": boy_info, "boyPoseData": request["boy"],
        "layerOrderByDepth": [
            {"id": "sky", "z": 1000.0},
            {"id": "mountains", "z": 38.0},
            {"id": "meadow", "z": 14.0},
            {"id": "walking_boy_complete", "z": boy_info["worldXYZ"][2]},
            *[{"id": x["id"], "z": x["worldXYZ"][2]} for x in rocks],
        ],
        "output": name, "outputSHA256": digest,
        "sourceCutoutsUnmodified": True,
        "approvedR3BackgroundUnmodified": True,
        "rockPosesUnmodified": True, "ownerArtisticApproval": False,
    }
    data_manifest = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode("utf8")
    _immutable(directory / "world-six-plane-poses.json", data_manifest)
    return {
        "status": "V8_R5_SIX_PLANES_RENDERED_PENDING_ART_REVIEW",
        "revision": revision, "layers": 6, "outputSHA256": digest,
        "relativeFolder": (BOY_ROOT_REL / revision).as_posix(),
        "originalFivePlanesUnmodified": True,
        "boyWorldPose": boy_info,
        "worldZByLayer": record["layerOrderByDepth"],
        "ownerArtisticApproval": False,
    }


def inspect_boy_pose(root: Path, revision: str):
    revision = _boy_revision(revision)
    directory = root.resolve() / BOY_ROOT_REL / revision
    report = json.loads((directory/"world-six-plane-poses.json").read_text("utf8"))
    if report.get("schema") != BOY_SCHEMA or report.get("revision") != revision:
        raise ValueError("Incorrect V8 R5 pose manifest")
    filename = directory / report["output"]
    if filename.is_symlink() or file_sha(filename) != report["outputSHA256"]:
        raise ValueError("R5 still changed on disk")
    with Image.open(filename) as original:
        output = original.convert("RGB")
        output.thumbnail((1040, 585), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        output.save(buf, "JPEG", quality=70, optimize=True)
    return {"status": "READY", "revision": revision, "layers": 6,
            "outputSHA256": report["outputSHA256"],
            "relativeFolder": (BOY_ROOT_REL/revision).as_posix(),
            "worldZByLayer": report["layerOrderByDepth"],
            "sampleBase64": base64.b64encode(buf.getvalue()).decode("ascii"),
            "sampleMimeType": "image/jpeg"}


def verify_boy_pose(root: Path, revision: str):
    revision = _boy_revision(revision)
    root = root.resolve()
    directory = root / BOY_ROOT_REL / revision
    report = json.loads((directory/"world-six-plane-poses.json").read_text("utf8"))
    if (report.get("schema") != BOY_SCHEMA or report.get("revision") != revision
            or report.get("parentRocksSHA256") != R4_PARENT_SHA
            or report.get("parentBackgroundSHA256") != APPROVED_R3_SHA):
        raise ValueError("R5 manifest parent/source mismatch")
    img, info, rocks = _boy_scene(root, report["boyPoseData"])
    if (info != report["boy"] or rocks != report["originalRockWorldPoses"]
            or hashlib.sha256(_png(img)).hexdigest() != report["outputSHA256"]
            or file_sha(directory / report["output"]) != report["outputSHA256"]):
        raise ValueError("Six-plane independent reproduction mismatch")
    return {"status": "V8_R5_SIX_PLANE_REPLAY_VERIFIED",
            "originalFivePlanesUnmodified": True,
            "layers": 6, "outputSHA256": report["outputSHA256"],
            "worldZByLayer": report["layerOrderByDepth"],
            "ownerArtisticApproval": False}
