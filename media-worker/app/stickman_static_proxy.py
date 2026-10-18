"""Narrow internal-network proxy for the separate free SVG/Remotion still renderer.

Exactly three fixed paths, no arbitrary script/media input, URL, output filename,
or cloud inference. This is independent of anime preprocessing and video queue.
"""
from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fastapi import HTTPException

STICKMAN_BASE_URL = os.getenv(
    "STICKMAN_RENDERER_BASE_URL",
    "http://stickman-renderer:8095",
).rstrip("/")

PATHS = {
    "render": ("/api/v1/stickman/render-run-still", "POST"),
    "inspect": ("/api/v1/stickman/run-still-inspect", "GET"),
    "preview": ("/api/v1/stickman/run-still-preview", "GET"),
}


def call_stickman(action: str) -> dict:
    if action not in PATHS:
        raise ValueError("Only fixed stickman RUN! benchmark operations are allowed")
    path, method = PATHS[action]
    request = Request(
        STICKMAN_BASE_URL + path,
        method=method,
        data=b"{}" if method == "POST" else None,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=120 if action == "render" else 20) as response:
            result = json.loads(response.read(100000).decode("utf8"))
    except (URLError, HTTPError, OSError, ValueError) as error:
        raise HTTPException(
            status_code=503,
            detail=f"Stickman renderer {action} failed: {str(error)[:250]}",
        ) from error
    if not isinstance(result, dict):
        raise HTTPException(status_code=502, detail="Invalid stickman renderer response")
    if action in {"render", "inspect"}:
        if (result.get("width"), result.get("height")) != (1080, 1920):
            raise HTTPException(status_code=502, detail="Stickman image dimensions invalid")
        if result.get("filePath") != (
            "generated/images/stickman-run-reference-svg-benchmark-v1.png"
        ):
            raise HTTPException(status_code=502, detail="Stickman output path invalid")
        digest = result.get("sha256")
        if not isinstance(digest, str) or len(digest) != 64:
            raise HTTPException(status_code=502, detail="Stickman missing SHA256")
    if action == "preview":
        data = result.get("previewBase64")
        if not isinstance(data, str) or len(data) > 60000:
            raise HTTPException(status_code=502, detail="Stickman preview is invalid or unbounded")
    return result
