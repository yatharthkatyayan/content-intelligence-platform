"""Fixed Film01 premium mirror STILL — local media-worker bridge only.

Generates NO video. Requests deterministic original vector art from isolated
Node sidecar, then independently checks native 1080x1920 persisted SVG/PNG
on the shared Windows-bound generated/images volume.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from fastapi import HTTPException

BASE = os.getenv("STICKMAN_RENDERER_BASE_URL", "http://stickman-renderer:8095").rstrip("/")
SVG = "stickman-film01-premium-reference-still-v1.svg"
PNG = "stickman-film01-premium-reference-still-v1.png"
ROOT = "generated/images/"
STILL_URL = "/api/v1/stickman/film01/premium-reference-still-v1"


def _request(which: str) -> dict:
    if which not in ("render", "preview", "inspect"):
        raise ValueError("Fixed still endpoint only")
    method = "POST" if which == "render" else "GET"
    suffix = "/render" if which == "render" else "/" + which
    request = Request(
        BASE + STILL_URL + suffix, method=method,
        data=b"{}" if method == "POST" else None,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=95 if which == "render" else 25) as response:
            payload = json.loads(response.read(400000))
    except (OSError, HTTPError, URLError, ValueError, TimeoutError) as error:
        raise HTTPException(status_code=503, detail="Premium SVG still renderer unavailable: " + str(error)[:160]) from error
    if not isinstance(payload, dict):
        raise HTTPException(status_code=502, detail="Still sidecar returned invalid data")
    if which == "preview":
        if (payload.get("filmId"), payload.get("mimeType"), payload.get("width"), payload.get("height")) != (
            "original.stickman.mirror-took-my-life.01", "image/png", 270, 480
        ):
            raise HTTPException(status_code=502, detail="Wrong still image identity or size")
        data = payload.get("previewBase64", "")
        if not isinstance(data, str) or not (1000 < len(data) < 240000):
            raise HTTPException(status_code=502, detail="Invalid bounded still preview")
        try:
            decoded = base64.b64decode(data, validate=True)
        except (ValueError, base64.binascii.Error) as exc:
            raise HTTPException(status_code=502, detail="Malformed still preview") from exc
        if decoded[:8] != b"\x89PNG\r\n\x1a\n":
            raise HTTPException(status_code=502, detail="Preview is not PNG")
        return payload
    for key, expected in {"svgFile": ROOT + SVG, "pngFile": ROOT + PNG,
                          "width": 1080, "height": 1920,
                          "renderer": "ORIGINAL_PREMIUM_SVG_STILL_RESVG",
                          "sourceImageEmbedded": False, "onScreenText": False,
                          "videoRendered": False, "productionReady": False,
                          "artApproved": False}.items():
        if payload.get(key) != expected:
            raise HTTPException(status_code=502, detail="Unexpected local SVG still metadata: " + key)
    for key in ("svgSha256", "pngSha256"):
        if not re.fullmatch("[0-9a-f]{64}", str(payload.get(key, ""))):
            raise HTTPException(status_code=502, detail="Missing still file digest")
    return payload


def inspect(images_dir: Path) -> dict:
    images_dir = Path(images_dir).resolve()
    svg_path = images_dir / SVG
    png_path = images_dir / PNG
    if not (svg_path.is_file() and png_path.is_file()):
        raise RuntimeError("Still SVG/PNG not found in shared Windows generated/images volume")
    svg = svg_path.read_bytes()
    data = png_path.read_bytes()
    if (not svg.startswith(b"<svg") or
        re.search(rb"<(?:text|image|use|script|foreignObject)\b", svg, re.I) or
        data[:8] != b"\x89PNG\r\n\x1a\n" or len(data) < 18000 or
        int.from_bytes(data[16:20], "big") != 1080 or
        int.from_bytes(data[20:24], "big") != 1920):
        raise RuntimeError("Original vector source or full-res PNG failed")
    return {
        "svgFile": ROOT + SVG, "pngFile": ROOT + PNG,
        "svgSha256": hashlib.sha256(svg).hexdigest(),
        "pngSha256": hashlib.sha256(data).hexdigest(),
        "svgBytes": len(svg), "pngBytes": len(data),
        "width": 1080, "height": 1920,
        "renderer": "ORIGINAL_PREMIUM_SVG_STILL_RESVG",
        "sourceImageEmbedded": False, "onScreenText": False,
        "videoRendered": False, "artApproved": False, "productionReady": False,
    }


def render(images_dir: Path) -> dict:
    metadata = _request("render")
    observed = inspect(images_dir)
    if any(metadata[k] != observed[k] for k in ("svgSha256", "pngSha256", "svgFile", "pngFile")):
        raise RuntimeError("Local PNG/SVG SHA does not match sidecar output")
    return {"status": metadata["status"], **observed}


def preview() -> dict:
    return _request("preview")
