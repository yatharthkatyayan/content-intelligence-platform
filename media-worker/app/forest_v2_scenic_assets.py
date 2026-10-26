"""Immutable V2 forest generated-scenic-art importer: approved three image pixels only.

Sources are three owner-downloaded ChatGPT images. Never trusts a filename, accepts
no user-provided path, doesn't modify original PNG masters or pre-existing outputs.
Scans the existing Windows MEDIA_ROOT/images first and bounded mounted Downloads next.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from fastapi import APIRouter, HTTPException
from PIL import Image

router = APIRouter()
MANIFEST = (Path(__file__).resolve().parent.parent /
    "assets/scene-packs/pastoral-forest/approach-b-v2/metadata/generated-image-input-manifest.json")
DOWNLOADS = Path(os.getenv("FOREST_SOURCE_DOWNLOADS", "/app/forest-source-downloads"))
RELATIVE = Path("images/scene-packs/pastoral-forest/approach-b-v2/source-generated")
MAX_SCAN = 6500
MAX_SOURCE_SIZE = 12_000_000


def manifest_items() -> list[dict]:
    data = json.loads(MANIFEST.read_text("utf8"))
    if (data.get("schema") != "FOREST_APPROACH_B_V2_GENERATED_IMAGE_INPUTS_V1"
        or data.get("referenceSize") != [1672, 941]
        or len(data.get("items", [])) != 3):
        raise ValueError("Unexpected signed V2 forest source inventory")
    return data["items"]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def identify(path: Path, items: list[dict]) -> dict | None:
    try:
        if path.is_symlink() or path.stat().st_size > MAX_SOURCE_SIZE:
            return None
        with Image.open(path) as im:
            if im.format != "PNG" or im.size != (1672, 941):
                return None
            candidates = [x for x in items if im.mode == x["mode"]]
            if not candidates:
                return None
            raw_hash = hashlib.sha256(im.tobytes()).hexdigest()
        for item in candidates:
            if raw_hash == item["pixelSHA256"]:
                return {"asset": item["name"], "sourceSHA256": digest(path),
                        "originalFileSHA256": item["fileSHA256"],
                        "sourcePixelSHA256": raw_hash,
                        "match": "EXACT_PIXEL_CONTENT", "name": path.name,
                        "sizeBytes": path.stat().st_size}
    except (OSError, ValueError):
        return None
    return None


def discover() -> tuple[dict, dict[str, Path]]:
    items = manifest_items()
    found = {}
    report = []
    scanned = 0
    roots = [(Path(os.getenv("MEDIA_ROOT", "/app/generated")) / "images",
              "generated/images"), (DOWNLOADS, "Downloads")]
    locations = []
    for root, label in roots:
        locations.append({"location": label, "mounted": root.is_dir()})
        if not root.is_dir():
            continue
        # Prevent scanning thousands of generated preview directories.
        paths = root.iterdir() if label == "generated/images" else root.rglob("*")
        for path in paths:
            scanned += 1
            if scanned > MAX_SCAN:
                break
            if not path.is_file() or path.is_symlink() or path.suffix.lower() != ".png":
                continue
            if label == "Downloads" and len(path.relative_to(root).parts) > 4:
                continue
            m = identify(path, [i for i in items if i["name"] not in found])
            if m:
                found[m["asset"]] = path
                report.append({"asset": m["asset"], "sourceLocation": label,
                               "detectedBy": m["match"], "downloadName": m["name"],
                               "sourceSHA256": m["sourceSHA256"],
                               "sizeBytes": m["sizeBytes"]})
        if scanned > MAX_SCAN or len(found) == len(items):
            break
    missing = [x["name"] for x in items if x["name"] not in found]
    return {"status": "READY" if not missing else "INCOMPLETE",
            "expectedAssets": len(items), "matchedCount": len(found),
            "scannedEntries": min(scanned, MAX_SCAN),
            "scanLimitReached": scanned > MAX_SCAN,
            "searched": locations, "matchedAssets": report,
            "missingAssets": missing}, found


def verified_installed(root: Path) -> dict:
    root = root.resolve()
    files = []
    for item in manifest_items():
        target = root / RELATIVE / item["name"]
        if target.is_file() and not target.is_symlink():
            matched = identify(target, [item])
            good = matched is not None and matched["asset"] == item["name"]
            files.append({"asset": item["name"], "verified": good,
                          "sha256": digest(target) if good else None})
        else:
            files.append({"asset": item["name"], "verified": False})
    return {"status": "READY" if all(f["verified"] for f in files)
            else "INCOMPLETE", "installed": files,
            "relativeFolder": str(RELATIVE).replace("\\", "/")}


def _copy_immutable(src: Path, dst: Path, source_sha: str) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        if not dst.is_symlink() and dst.is_file() and digest(dst) == source_sha:
            return "REUSED_IDENTICAL"
        raise FileExistsError("Refuse to overwrite existing V2 asset: " + dst.name)
    with tempfile.NamedTemporaryFile(prefix=".forest-v2-", dir=dst.parent,
                                      delete=False) as stream:
        tmp = Path(stream.name)
        with src.open("rb") as reader:
            shutil.copyfileobj(reader, stream, 1048576)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        if digest(tmp) != source_sha:
            raise ValueError("Source changed during immutable copy")
        os.replace(tmp, dst)
    finally:
        tmp.unlink(missing_ok=True)
    return "INSTALLED"


def install(root: Path) -> dict:
    root = root.resolve()
    info, found = discover()
    if info["status"] != "READY":
        raise ValueError("Owner V2 downloaded images are not visible on Windows mounts: "
                         + ", ".join(info["missingAssets"]))
    files = []
    for item in manifest_items():
        src = found[item["name"]]
        m = identify(src, [item])
        if m is None:
            raise ValueError("Verified V2 source changed: " + item["name"])
        dest = root / RELATIVE / item["name"]
        state = _copy_immutable(src, dest, m["sourceSHA256"])
        files.append({"asset": item["name"], "sha256": m["sourceSHA256"],
                      "pixelSHA256": item["pixelSHA256"], "status": state})
    verify = verified_installed(root)
    if verify["status"] != "READY":
        raise ValueError("V2 original image import verification failed")
    return {"status": "READY", "sceneId": "pastoral-forest-approach-b-v2",
            "files": files, "relativeFolder": verify["relativeFolder"],
            "originalSourceCountUnaffected": 9,
            "ownerVisualApproval": False, "videoRendered": False}


@router.get("/api/v1/media/forest-approach-b-v2/source-discover")
def discover_route():
    try:
        return discover()[0]
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/source-status")
def status_route():
    try:
        return verified_installed(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.post("/api/v1/media/forest-approach-b-v2/source-install")
def install_route():
    try:
        return install(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
