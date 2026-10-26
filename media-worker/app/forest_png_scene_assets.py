"""Bounded, SHA-exact ingestion of 9 approved Windows-downloaded forest PNGs.

No arbitrary user-supplied paths, no image regeneration, no network downloads,
no modification to prior SVG pack. Mounted Windows Downloads is READ ONLY.
"""
from __future__ import annotations
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image

router = APIRouter()
MANIFEST = (Path(__file__).resolve().parent.parent /
    "assets/scene-packs/pastoral-forest/approach-b-png-v1/source-manifest.json")
DOWNLOADS = Path(os.getenv("FOREST_SOURCE_DOWNLOADS", "/app/forest-source-downloads"))
MAX_SCAN_ENTRIES = 6000
MAX_DEPTH = 4
SCENE_RELATIVE = Path("images/scene-packs/pastoral-forest/approach-b-png-v1")
MAX_FILE_BYTES = 15_000_000

def digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while (chunk := fh.read(1024 * 1024)):
            h.update(chunk)
    return h.hexdigest()

def manifest_items() -> list[dict]:
    root = json.loads(MANIFEST.read_text("utf8"))
    if root.get("schema") != "FOREST_PNG_MASTER_SOURCES_V1" or len(root.get("items", [])) != 9:
        raise ValueError("Unexpected forest source manifest")
    return root["items"]

def scan_downloads() -> dict:
    items = manifest_items()
    by_size = {}
    for item in items:
        by_size.setdefault(item["bytes"], []).append(item)
    found: dict[str, Path] = {}
    matches = []
    eligible = 0
    entries = 0
    if DOWNLOADS.is_dir():
        for path in DOWNLOADS.rglob("*"):
            entries += 1
            if entries > MAX_SCAN_ENTRIES:
                break
            if not path.is_file() or path.is_symlink() or path.suffix.lower() != ".png":
                continue
            try:
                if len(path.relative_to(DOWNLOADS).parts) > MAX_DEPTH:
                    continue
                size = path.stat().st_size
            except OSError:
                continue
            candidates = by_size.get(size, [])
            if not candidates or size > MAX_FILE_BYTES:
                continue
            eligible += 1
            actual = digest_file(path)
            for item in candidates:
                if item["sha256"] == actual:
                    # Never expose owner-private full Windows path in receipt.
                    found.setdefault(item["name"], path)
                    matches.append({"asset":item["name"],"downloadFilename":path.name,
                                    "sha256":actual,"sizeBytes":size})
    missing = [item["name"] for item in items if item["name"] not in found]
    return {"status":"READY" if not missing else "INCOMPLETE",
            "downloadMountPresent": DOWNLOADS.is_dir(),
            "scannedEntries":min(entries, MAX_SCAN_ENTRIES),
            "scanLimitReached":entries > MAX_SCAN_ENTRIES,
            "candidateFilesHashed":eligible,"matchedAssets":matches,
            "matchedCount":len(items)-len(missing),"expectedCount":len(items),
            "missingAssets":missing,"_paths":found}

def _target(media_root: Path) -> Path:
    return media_root.resolve() / SCENE_RELATIVE

def _verify_source(path: Path, item: dict) -> None:
    if path.stat().st_size != item["bytes"] or digest_file(path) != item["sha256"]:
        raise ValueError("Original PNG hash changed before copy: "+item["name"])
    with Image.open(path) as im:
        if im.format != "PNG" or im.size != (item["width"], item["height"]) or im.mode != item["mode"]:
            raise ValueError("Original image pixels/format mismatch: "+item["name"])
        im.verify()

def _write_immutable(path: Path, data_path: Path, item: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() or path.is_symlink():
        if path.is_symlink() or not path.is_file() or digest_file(path) != item["sha256"]:
            raise FileExistsError("Refusing to replace existing user image: "+path.name)
        return "REUSED_IDENTICAL"
    # The source is read-only, the new output is permanent under mounted generated.
    with tempfile.NamedTemporaryFile(prefix=".forest-source-", dir=path.parent, delete=False) as f:
        tmp=Path(f.name)
        with data_path.open("rb") as source:
            shutil.copyfileobj(source,f,1024*1024)
        f.flush()
        os.fsync(f.fileno())
    try:
        if digest_file(tmp)!=item["sha256"]:
            raise ValueError("Source changed while copying: "+item["name"])
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)
    return "INSTALLED"

def _safe_json_write(path: Path, content: bytes) -> str:
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() or path.is_symlink():
        if path.is_symlink() or not path.is_file() or hashlib.sha256(path.read_bytes()).digest() != hashlib.sha256(content).digest():
            raise FileExistsError("Existing manifest differs: "+str(path))
        return "REUSED_IDENTICAL"
    with tempfile.NamedTemporaryFile(prefix=".forest-manifest-",dir=path.parent,delete=False) as f:
        temp=Path(f.name)
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)
    return "INSTALLED"

def install(media_root: Path) -> dict:
    scan = scan_downloads()
    if scan["status"]!="READY":
        raise ValueError("Missing exact Windows PNG sources: "+", ".join(scan["missingAssets"]))
    items = manifest_items()
    # Validate all before any writes.
    for item in items:
        _verify_source(scan["_paths"][item["name"]],item)
    base=_target(media_root)
    results=[]
    for item in items:
        dest=base/"source-png"/item["name"]
        outcome=_write_immutable(dest,scan["_paths"][item["name"]],item)
        results.append({"name":item["name"],"sha256":item["sha256"],
                        "status":outcome,"bytes":item["bytes"]})
    manifest_bytes=MANIFEST.read_bytes().replace(b"\r\n",b"\n")
    manifest_state=_safe_json_write(base/"metadata"/"source-manifest.json",manifest_bytes)
    return {"status":"READY","sceneId":"pastoral-forest-approach-b-png-v1",
            "windowsRelativeFolder":SCENE_RELATIVE.as_posix(),
            "pngSourceCount":len(results),"files":results,
            "manifestStatus":manifest_state,"allSourceHashesVerified":True,
            "allElementsFromSources":True,"videoRendered":False}

def verify_installed(media_root: Path) -> dict:
    base=_target(media_root)
    results=[]
    for item in manifest_items():
        f=base/"source-png"/item["name"]
        ok=(f.is_file() and not f.is_symlink() and f.stat().st_size==item["bytes"]
            and digest_file(f)==item["sha256"])
        results.append({"name":item["name"],"present":f.is_file(),"sha256Matches":ok})
    return {"status":"READY" if all(x["sha256Matches"] for x in results)
             else "INCOMPLETE","pngSourceCount":len(results),
            "checks":results,
            "windowsRelativeFolder":SCENE_RELATIVE.as_posix()}

@router.get("/api/v1/media/forest-approach-b-png-v1/discover")
def discover_route():
    try:
        r=scan_downloads()
        r.pop("_paths",None)
        return r
    except (OSError,ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

@router.post("/api/v1/media/forest-approach-b-png-v1/install")
def install_route():
    try:
        return install(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409,detail=str(e)) from e
    except (OSError,ValueError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e

@router.get("/api/v1/media/forest-approach-b-png-v1/status")
def status_route():
    try:
        return verify_installed(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except (OSError,ValueError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e
