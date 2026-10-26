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
# Canonical Windows location C:\\contentplatform\\contentplatform\\generated\\images
# is already host-mounted via CONTENT_PLATFORM_GENERATED_HOST_PATH => MEDIA_ROOT/images.
# Search it FIRST. Downloads is only a backward-compatible secondary location.
def source_roots() -> tuple[Path, ...]:
    media_root = Path(os.getenv("MEDIA_ROOT", "/app/generated"))
    return (media_root / "images", DOWNLOADS)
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

def pixel_sha(path: Path, mode: str, dimensions: tuple[int,int]) -> str | None:
    """Content identity independent of PNG metadata/compression/EXIF."""
    try:
        with Image.open(path) as image:
            if image.format != "PNG" or image.size != dimensions:
                return None
            normalized=image.convert(mode) if image.mode != mode else image
            return hashlib.sha256(normalized.tobytes()).hexdigest()
    except (OSError,ValueError):
        return None

def scan_downloads() -> dict:
    """Find exact originals in Windows generated/images before Downloads.

    The worker already has the owner's generated root mounted at /app/generated.
    Avoid broad recursive searching over unrelated generated output (videos).
    Only root files in generated/images are searched (legacy ChatGPT downloads),
    plus a bounded Downloads fallback; no arbitrary caller paths.
    """
    items=manifest_items()
    by_size: dict[int,list] = {}
    by_dims: dict[tuple[int,int],list] = {}
    for entry in items:
        by_size.setdefault(entry["bytes"],[]).append(entry)
        by_dims.setdefault((entry["width"],entry["height"]),[]).append(entry)
    found: dict[str,Path] = {}
    matches=[]
    scanned=0
    dims_matched=0
    size_hashed=0
    pixels_checked=0
    searched=[]
    for root in source_roots():
        if not root.is_dir():
            searched.append({"location":"generated/images" if root==source_roots()[0]
                             else "Downloads","present":False})
            continue
        label="generated/images" if root==source_roots()[0] else "Downloads"
        searched.append({"location":label,"present":True})
        if label=="generated/images":
            # Everything relevant already resides in this owner-designated folder;
            # do not recurse into preview/scene-packs output trees.
            candidate_paths=root.iterdir()
        else:
            candidate_paths=root.rglob("*")
        for path in candidate_paths:
            scanned+=1
            if scanned>MAX_SCAN_ENTRIES:break
            if not path.is_file() or path.is_symlink() or path.suffix.lower()!=".png":
                continue
            try:
                if label=="Downloads" and len(path.relative_to(root).parts)>MAX_DEPTH:
                    continue
                size=path.stat().st_size
                if size<10000 or size>MAX_FILE_BYTES:
                    continue
                with Image.open(path) as im:
                    if im.format!="PNG":
                        continue
                    dims=im.size
            except (OSError,ValueError):
                continue
            candidates=by_dims.get(dims,[])
            if not candidates:
                continue
            dims_matched+=1
            byte_hash=None
            if size in by_size:
                size_hashed+=1
                byte_hash=digest_file(path)
            for item in candidates:
                if item["name"] in found:
                    continue
                method=None
                if size==item["bytes"] and byte_hash==item["sha256"]:
                    method="EXACT_BYTES"
                else:
                    pixels_checked+=1
                    if pixel_sha(path,item["mode"],dims)==item["pixelSha256"]:
                        method="PIXEL_IDENTICAL_REENCODE"
                if method:
                    found[item["name"]]=path
                    matches.append({"asset":item["name"],"downloadFilename":path.name,
                                    "sourceLocation":label,
                                    "detectedBy":method,"sizeBytes":size})
        if scanned>MAX_SCAN_ENTRIES or len(found)==len(items):
            break
    missing=[item["name"] for item in items if item["name"] not in found]
    return {"status":"READY" if not missing else "INCOMPLETE",
            "generatedImagesMountPresent":source_roots()[0].is_dir(),
            "downloadMountPresent":DOWNLOADS.is_dir(),
            "sourceRootsSearched":searched,
            "scannedEntries":min(scanned,MAX_SCAN_ENTRIES),
            "scanLimitReached":scanned>MAX_SCAN_ENTRIES,
            "dimensionMatchedPngs":dims_matched,
            "candidateFilesHashed":size_hashed,
            "candidateDecodedImagesChecked":pixels_checked,
            "matchedAssets":matches,"matchedCount":len(found),
            "expectedCount":len(items),"missingAssets":missing,"_paths":found}


def _target(media_root: Path) -> Path:
    return media_root.resolve() / SCENE_RELATIVE

def _verify_source(path: Path, item: dict) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or unsafe PNG source: "+item["name"])
    if path.stat().st_size>MAX_FILE_BYTES:
        raise ValueError("PNG source too large: "+item["name"])
    fileSha=digest_file(path)
    if fileSha != item["sha256"]:
        pixels=pixel_sha(path,item["mode"],(item["width"],item["height"]))
        if pixels!=item["pixelSha256"]:
            raise ValueError("PNG content not original: "+item["name"])
    return fileSha

def _write_immutable(path: Path, data_path: Path, expected_file_sha: str) -> str:
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() or path.is_symlink():
        if path.is_symlink() or not path.is_file() or digest_file(path)!=expected_file_sha:
            raise FileExistsError("Refusing to replace existing user PNG: "+path.name)
        return "REUSED_IDENTICAL"
    with tempfile.NamedTemporaryFile(prefix=".forest-source-",dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        with data_path.open("rb") as src:
            shutil.copyfileobj(src,f,1024*1024)
        f.flush()
        os.fsync(f.fileno())
    try:
        if digest_file(tmp)!=expected_file_sha:
            raise ValueError("PNG changed during copy: "+path.name)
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
    scan=scan_downloads()
    if scan["status"]!="READY":
        raise ValueError("Missing original Windows PNG source pixels: "+", ".join(scan["missingAssets"]))
    items=manifest_items()
    actual_sha={}
    for item in items:
        actual_sha[item["name"]]=_verify_source(scan["_paths"][item["name"]],item)
    base=_target(media_root)
    results=[]
    for item in items:
        dest=base/"source-png"/item["name"]
        state=_write_immutable(dest,scan["_paths"][item["name"]],actual_sha[item["name"]])
        results.append({"name":item["name"],"sha256":actual_sha[item["name"]],
                        "originalFileSHA256":item["sha256"],"pixelSha256":item["pixelSha256"],
                        "status":state,"bytes":dest.stat().st_size})
    original_manifest=MANIFEST.read_bytes().replace(b"\r\n",b"\n")
    manifest_state=_safe_json_write(base/"metadata"/"source-manifest.json",original_manifest)
    verified={"schema":"FOREST_PNG_IMPORT_PIXEL_VERIFIED_V2",
              "originalSourceManifestSHA256":hashlib.sha256(original_manifest).hexdigest(),
              "images":results}
    verified_bytes=(json.dumps(verified,indent=2)+"\n").encode("utf8")
    verified_state=_safe_json_write(base/"metadata"/"import-verified.json",verified_bytes)
    return {"status":"READY","sceneId":"pastoral-forest-approach-b-png-v1",
            "windowsRelativeFolder":SCENE_RELATIVE.as_posix(),
            "pngSourceCount":len(results),"files":results,
            "manifestStatus":manifest_state,"verifiedManifestStatus":verified_state,
            "allSourcePixelHashesVerified":True,"videoRendered":False}

def verify_installed(media_root: Path) -> dict:
    base=_target(media_root)
    verify_path=base/"metadata"/"import-verified.json"
    verified=None
    if verify_path.is_file() and not verify_path.is_symlink():
        verified=json.loads(verify_path.read_text("utf8"))
    pinned={r["name"]:r for r in (verified or {}).get("images",[])}
    results=[]
    for item in manifest_items():
        path=base/"source-png"/item["name"]
        record=pinned.get(item["name"])
        ok=(record is not None and path.is_file() and not path.is_symlink()
            and digest_file(path)==record["sha256"]
            and pixel_sha(path,item["mode"],(item["width"],item["height"]))==item["pixelSha256"])
        results.append({"name":item["name"],"present":path.is_file(),"sha256Matches":ok})
    return {"status":"READY" if all(x["sha256Matches"] for x in results) else "INCOMPLETE",
            "pngSourceCount":len(results),"checks":results,
            "windowsRelativeFolder":SCENE_RELATIVE.as_posix()}


def inventory_downloads() -> dict:
    """Bounded metadata-only inventory; do not return unrelated private filenames."""
    import collections
    extensions = collections.Counter()
    dimensions = collections.Counter()
    pngs = []
    traversed = 0
    if DOWNLOADS.is_dir():
        for path in DOWNLOADS.rglob("*"):
            traversed += 1
            if traversed > MAX_SCAN_ENTRIES:
                break
            if path.is_symlink() or not path.is_file():
                continue
            ext=path.suffix.lower()
            if ext not in (".png",".webp",".jpg",".jpeg"):
                continue
            extensions[ext] += 1
            try:
                stat=path.stat()
                if stat.st_size<10000 or stat.st_size>MAX_FILE_BYTES:
                    continue
                with Image.open(path) as im:
                    dims=im.size
                    mode=im.mode
                    formatname=im.format
                dimensions[str(dims[0])+"x"+str(dims[1])] += 1
                lower=path.stem.lower()
                relevant=any(token in lower for token in (
                    "chatgpt","image","forest","tree","boy","sky","ground",
                    "meadow","rock","mountain","layer","olive","pine",
                    "background","pastel"))
                pngs.append({"filename":path.name if relevant else None,
                             "dimension":list(dims),
                             "mode":mode,"format":formatname,
                             "sizeBytes":stat.st_size,"modifiedEpoch":int(stat.st_mtime),
                             "relevantFilename":relevant})
            except (OSError,ValueError):
                continue
    recent=sorted(pngs,key=lambda x:x["modifiedEpoch"],reverse=True)[:50]
    return {"status":"READY","downloadMountPresent":DOWNLOADS.is_dir(),
            "scannedEntries":min(traversed,MAX_SCAN_ENTRIES),
            "imageExtensions":dict(extensions),
            "commonDimensions":dimensions.most_common(16),
            "recentRasterMetadata":recent}

@router.get("/api/v1/media/forest-approach-b-png-v1/inventory")
def inventory_route():
    try:
        return inventory_downloads()
    except OSError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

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
