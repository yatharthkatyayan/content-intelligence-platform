"""Generic, deterministic reference-PNG -> complete registered RGBA scene cards.

One asset-preparation tool for all illustrated multiplane subjects. Artwork,
mask polygons, colors and Z are all scene JSON data: no wizard/dragon/rock
branches and no changes to the existing renderer/camera.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from . import multiplane_scene_config as scene

PACK_RE = re.compile(r"pack-[a-z0-9][a-z0-9-]{2,54}$")
ID_RE = re.compile(r"[a-z][a-z0-9_-]{0,63}$")
MAX_LAYERS = 32


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _atomic_new(path: Path, b: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != b:
            raise FileExistsError("Immutable art pack collision: " + str(path))
        return
    with path.open("xb") as f:
        f.write(b)


def _points(points, w, h):
    if not isinstance(points, list) or not 3 <= len(points) <= 500:
        raise ValueError("Polygon needs 3..500 points")
    p = np.asarray(points)
    if p.shape != (len(points), 2) or p.dtype.kind not in "iu" or (
        p[:, 0].min() < 0 or p[:, 1].min() < 0 or
        p[:, 0].max() >= w or p[:, 1].max() >= h
    ):
        raise ValueError("Polygon point outside source canvas")
    return p.astype(np.int32)


def _polygons(spec, key, mask, value, w, h):
    group = spec.get(key, [])
    if not isinstance(group, list) or len(group) > 48:
        raise ValueError(key + " expects <=48 polygons")
    for vertices in group:
        cv2.fillPoly(mask, [_points(vertices, w, h)], value)


def _mask(spec, pixels):
    h, w = pixels.shape[:2]
    if not isinstance(spec, dict):
        raise ValueError("Layer mask must be a JSON object")
    allowed = {"full", "polygons", "paletteRules", "forcePolygons",
               "removePolygons", "repaintPolygons", "closePx", "dilatePx", "holeFillMax"}
    if set(spec) - allowed:
        raise ValueError("Unknown generic mask keys")
    m = np.full((h, w), 255 if spec.get("full") is True else 0, np.uint8)
    _polygons(spec, "polygons", m, 255, w, h)
    rules = spec.get("paletteRules", [])
    if not isinstance(rules, list) or len(rules) > 12:
        raise ValueError("At most 12 palette rules")
    # Accept only explicit numerical channel comparisons. No executable rules.
    p = pixels.astype(np.int16)
    for rule in rules:
        if not isinstance(rule, dict) or set(rule) - {
            "bounds", "minRGB", "maxRGB", "minRG", "minRB", "minGB"
        }:
            raise ValueError("Invalid palette rule")
        box = rule.get("bounds", [0, 0, w, h])
        if (not isinstance(box, list) or len(box) != 4 or
            any(type(x) is not int for x in box) or
            not (0 <= box[0] < box[2] <= w and
                 0 <= box[1] < box[3] <= h)):
            raise ValueError("Invalid palette bounds")
        ys = slice(box[1], box[3])
        xs = slice(box[0], box[2])
        colors = p[ys, xs]
        keep = np.ones(colors.shape[:2], dtype=bool)
        for key, sign in (("minRGB", 1), ("maxRGB", -1)):
            if key in rule:
                vals = rule[key]
                if (not isinstance(vals, list) or len(vals) != 3 or
                    any(type(v) is not int or v < 0 or v > 255 for v in vals)):
                    raise ValueError("Palette RGB threshold invalid")
                for i in range(3):
                    keep &= colors[:, :, i] >= vals[i] if sign == 1 else colors[:, :, i] <= vals[i]
        for key, a, b in (("minRG", 0, 1), ("minRB", 0, 2), ("minGB", 1, 2)):
            if key in rule:
                v = rule[key]
                if type(v) is not int or not -255 <= v <= 255:
                    raise ValueError("Invalid color-difference threshold")
                keep &= colors[:, :, a] - colors[:, :, b] >= v
        m[ys, xs][keep] = 255
    close = spec.get("closePx", 0)
    dilation = spec.get("dilatePx", 0)
    if (type(close) is not int or type(dilation) is not int or
        not 0 <= close <= 31 or not 0 <= dilation <= 15):
        raise ValueError("Excessive mask morphology")
    if close:
        n = close | 1
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)))
    if dilation:
        n = dilation * 2 + 1
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)))
    limit = spec.get("holeFillMax", 0)
    if type(limit) is not int or not 0 <= limit <= 50000:
        raise ValueError("holeFillMax outside range")
    if limit:
        inv = (255 - m)
        count, labels, stats, _ = cv2.connectedComponentsWithStats(inv, 8)
        for k in range(1, count):
            x, y, cw, ch, area = stats[k]
            if x > 0 and y > 0 and x+cw < w and y+ch < h and area <= limit:
                m[labels == k] = 255
    _polygons(spec, "forcePolygons", m, 255, w, h)
    _polygons(spec, "removePolygons", m, 0, w, h)
    return m


def _image_bytes(arr):
    out = io.BytesIO()
    Image.fromarray(arr, "RGBA").save(out, "PNG", optimize=True)
    return out.getvalue()


def prepare(root: Path, payload: dict):
    root = root.resolve()
    if not isinstance(payload, dict) or set(payload) != {"packId", "source", "layers"}:
        raise ValueError("Expected packId, SHA-verified source, ordered layers")
    pack = payload["packId"]
    if not isinstance(pack, str) or not PACK_RE.fullmatch(pack):
        raise ValueError("Invalid immutable art-pack ID")
    source = payload["source"]
    if not isinstance(source, dict) or set(source) != {"asset", "sha256"}:
        raise ValueError("Expected source asset and SHA256")
    raw, kind, _ = scene._source(root, source)
    if kind != ".png":
        raise ValueError("Original illustration must be a PNG")
    with Image.open(io.BytesIO(raw)) as im:
        if im.width * im.height > 5_000_000:
            raise ValueError("Illustration too large")
        original = np.asarray(im.convert("RGB"))
    h, w = original.shape[:2]
    inputs = payload["layers"]
    if not isinstance(inputs, list) or not 2 <= len(inputs) <= MAX_LAYERS:
        raise ValueError("Art pack requires 2..32 independent layers")
    ids = set()
    cards = []
    for item in inputs:
        if not isinstance(item, dict) or set(item) != {"id", "z", "mask"}:
            raise ValueError("Each layer needs only id, z, mask")
        name = item["id"]
        if not isinstance(name, str) or not ID_RE.fullmatch(name) or name in ids:
            raise ValueError("Duplicate/invalid layer id")
        ids.add(name)
        z = item["z"]
        if type(z) not in (int, float) or not 0.25 <= float(z) <= 5000:
            raise ValueError("Invalid layer z")
        mask = _mask(item["mask"], original)
        if not np.any(mask):
            raise ValueError("Empty transparent cutout: " + name)
        cards.append((name, float(z), mask))
    cards.sort(key=lambda item: -item[1])
    # Each opaque source pixel is visible at its nearest owning layer.
    # Fill hidden portions of distant cards before motion, never leave copied
    # hidden foreground baked into the sky/terrain. Pixel-perfect camera-zero
    # reconstruction is checked after the renderer finishes.
    target = root / "images" / "scene-packs" / "reference-derived" / pack
    layer_specs = []
    layers_data = []
    closer = np.zeros((h, w), np.uint8)
    for name, z, mask in reversed(cards):
        closer = cv2.bitwise_or(closer, mask)
    for name, z, mask in cards:
        # Earlier source is blocked by any physically nearer mask.
        above = np.zeros((h, w), np.uint8)
        for other_name, other_z, other_mask in cards:
            if other_z < z:
                above |= other_mask
        hole = cv2.bitwise_and(mask, above)
        # Operator-declared hidden-art restoration: repaint clipped original
        # foreground fragments even when rough alpha misses some fringe pixels.
        # This is universal scene data, never subject-specific renderer code.
        extra = np.zeros((h, w), np.uint8)
        spec = next(item["mask"] for item in inputs if item["id"] == name)
        _polygons(spec, "repaintPolygons", extra, 255, w, h)
        hole = cv2.bitwise_or(hole, cv2.bitwise_and(extra, mask))
        painted = cv2.inpaint(original, hole, 5, cv2.INPAINT_TELEA) if np.any(hole) else original
        rgba = np.dstack((painted, mask))
        png = _image_bytes(rgba)
        rel = "scene-packs/reference-derived/" + pack + "/" + name + ".png"
        _atomic_new(root / "images" / rel, png)
        layer_specs.append({"id": name, "asset": rel, "sha256": _sha(png),
                            "z": z, "pose": {"screenX": 0, "screenY": 0,
                                              "scaleX": 1, "scaleY": 1}})
        layers_data.append({"id": name, "z": z, "alphaPixels": int(np.count_nonzero(mask)),
                            "asset": rel, "sha256": _sha(png)})
    rev = "scene-" + pack.removeprefix("pack-")
    spec = {"revision": rev, "canvas": [w, h], "layers": layer_specs}
    render = scene.render(root, spec)
    return {"status": "REFERENCE_ART_PACK_RENDERED_FOR_VISUAL_QA",
            "packId": pack, "source": source, "layers": layers_data,
            "sceneRevision": rev, "outputSHA256": render["outputSHA256"],
            "sceneFolder": render["relativeFolder"],
            "openingFrameArtisticApproved": False,
            "reusableSceneJson": spec,
            "note": "Review actual alpha cutouts and first-frame pixel registration, not hashes alone"}
