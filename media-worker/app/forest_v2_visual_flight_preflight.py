"""Windows-only fixed-world camera-travel stills for the provisional forest V2 visual fit.

Not a final video or assertion of 6DOF coverage. All source props are stationary;
only the established test camera advances. Retain source/pose artifact hashes.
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
from PIL import Image

from . import forest_approach_b_camera_v1 as v1
from . import forest_v2_scene_preview as v2
from . import forest_v2_visual_fit as fit
from .forest_v2_reference_alignment import _immutable, file_sha

router = APIRouter()
DEST = fit.OUTPUT_REL / "camera-qa"
LABEL_TIMES = {"opening": 0.0, "near": 2.0, "middle": 4.0, "late": 5.75}
WIDTH, HEIGHT = 1280, 720
MANIFEST = "visual-fit-tree-wide-camera-qa-v1.json"


def _png(im: Image.Image) -> bytes:
    output = io.BytesIO()
    im.save(output, format="PNG", optimize=True)
    return output.getvalue()


def render(root: Path) -> dict:
    root = root.resolve()
    if fit.replay_verify(root)["status"] != "VISUAL_FIT_REPLAY_VERIFIED":
        raise ValueError("Visual-fit start world is not replayable")
    baseline = fit._gold_scene(root)
    chosen = fit._propose_scene(baseline, "tree-wide")
    source = json.loads((root / fit.OUTPUT_REL / fit.MANIFEST).read_text("utf8"))
    if fit._props(chosen) != source["candidates"]["tree-wide"]["worldProps"]:
        raise ValueError("Selected tree-wide world positions do not match verified static snapshot")
    output = root / DEST
    frames = []
    for label, t in LABEL_TIMES.items():
        camera = v1.camera_at(t)
        still = v2.frame(chosen, t, (WIDTH, HEIGHT))
        raw = _png(still)
        filename = "visual-fit-tree-wide-"+label+".png"
        _immutable(output/filename, raw)
        frames.append({"label": label, "seconds": t, "filename": filename,
                       "imageSHA256": hashlib.sha256(raw).hexdigest(),
                       "camera": {"x": camera.x, "y": camera.y, "z": camera.z,
                                  "yaw": camera.yaw, "pitchDown": camera.pitch_down}})
    document = {
        "schema": "FOREST_V2_TREE_WIDE_FIXED_CAMERA_TRAVEL_STILLS_V1",
        "status": "MULTIVIEW_STATIC_QA_AWAITING_REVIEW",
        "sourceVisualFitManifestSHA256": file_sha(root / fit.OUTPUT_REL / fit.MANIFEST),
        "candidate": "tree-wide",
        "sourceCandidateOpeningSHA256": source["candidates"]["tree-wide"]["openingSHA256"],
        "allWorldProps": fit._props(chosen),
        "fullCameraDegreesOfFreedomVerified": False,
        "nearPlaneClippingValidated": False,
        "groundAndOcclusionApproved": False,
        "artisticApproved": False,
        "videoRendered": False,
        "frames": frames,
    }
    raw = (json.dumps(document, sort_keys=True, indent=2) + "\n").encode("utf8")
    _immutable(output/MANIFEST, raw)
    return {"status": document["status"], "frames": [{"label": f["label"], "time": f["seconds"],
                "sha256": f["imageSHA256"]} for f in frames],
            "manifestSHA256": hashlib.sha256(raw).hexdigest(),
            "relativeFolder": str(DEST).replace("\\", "/"),
            "objectsDepthLocked": 10, "artisticApproved": False, "videoRendered": False}


def verify(root: Path) -> dict:
    root = root.resolve()
    manifest = json.loads((root / DEST / MANIFEST).read_text("utf8"))
    if manifest["schema"] != "FOREST_V2_TREE_WIDE_FIXED_CAMERA_TRAVEL_STILLS_V1":
        raise ValueError("Invalid camera stills")
    baseline = fit._gold_scene(root)
    chosen = fit._propose_scene(baseline, "tree-wide")
    if manifest["allWorldProps"] != fit._props(chosen):
        raise ValueError("World props shifted after still generation")
    if len(manifest["frames"]) != len(LABEL_TIMES):
        raise ValueError("Missing one of four camera poses")
    for f in manifest["frames"]:
        if f["label"] not in LABEL_TIMES or f["seconds"] != LABEL_TIMES[f["label"]]:
            raise ValueError("Unexpected camera sample")
        camera = v1.camera_at(f["seconds"])
        if f["camera"] != {"x": camera.x, "y": camera.y, "z": camera.z,
                           "yaw": camera.yaw, "pitchDown": camera.pitch_down}:
            raise ValueError("Camera pose drifted")
        raw = _png(v2.frame(chosen, f["seconds"], (WIDTH, HEIGHT)))
        if hashlib.sha256(raw).hexdigest() != f["imageSHA256"]:
            raise ValueError("Camera still cannot be reproduced from saved world")
        if file_sha(root / DEST / f["filename"]) != f["imageSHA256"]:
            raise ValueError("Camera still file changed")
    return {"status": "CAMERA_STILLS_REPLAY_VERIFIED", "framesVerified": 4,
            "worldPropCount": 10, "visualAndCameraApproved": False, "videoRendered": False}


def inspect(root: Path, label: str) -> dict:
    if label not in LABEL_TIMES:
        raise ValueError("Unknown pinned camera inspection still")
    folder = root.resolve() / DEST
    manifest = json.loads((folder / MANIFEST).read_text("utf8"))
    row = next(r for r in manifest["frames"] if r["label"] == label)
    path = folder / row["filename"]
    if path.is_symlink() or file_sha(path) != row["imageSHA256"]:
        raise ValueError("Fixed-world test image modified")
    with Image.open(path) as src:
        preview = src.convert("RGB")
        preview.thumbnail((640, 360), Image.Resampling.LANCZOS)
        out = io.BytesIO()
        preview.save(out, format="JPEG", quality=48, optimize=True)
    return {"status": "READY", "label": label, "seconds": row["seconds"],
            "camera": row["camera"], "sha256": row["imageSHA256"],
            "sampleBase64": base64.b64encode(out.getvalue()).decode("ascii"),
            "sampleMimeType": "image/jpeg", "visualAndCameraApproved": False}


@router.post("/api/v1/media/forest-approach-b-v2/visual-fit-camera-qa")
def render_route():
    try:
        return render(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError, KeyError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/visual-fit-camera-replay-verify")
def verify_route():
    try:
        return verify(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except (ValueError, OSError, KeyError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/visual-fit-camera-inspect/{label}")
def inspect_route(label: str):
    try:
        return inspect(Path(os.getenv("MEDIA_ROOT", "/app/generated")), label)
    except (ValueError, OSError, KeyError, StopIteration) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
