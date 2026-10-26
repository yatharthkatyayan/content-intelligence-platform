"""Install SHA-pinned true-vector forest SVG cutouts into Windows mounted images.

The bundled GitHub sources are the exact previously generated SVGs. This opt-in,
no-argument action preserves originals, rejects different existing files, and
registers the reusable kit without modifying existing image catalog entries.
No media is rendered or downloaded.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter()
PACK = "pastoral-forest/approach-b-v1"
PACK_ID = "pastoral-forest-approach-b-v1"
BUNDLED = (Path(__file__).resolve().parent.parent / "assets"
           / "scene-packs" / "pastoral-forest" / "approach-b-v1")
SVG_FILES = (
    "character_white_hair_walking.svg",
    "forest_treeline_midground.svg",
    "mountains_hills_far.svg",
    "rocks_leaves_left.svg",
    "rocks_shrubs_right.svg",
    "tree_olive_hero.svg",
    "tree_pine_hero.svg",
)
METADATA_FILES = ("asset-manifest.json", "opening-hybrid-layout.json",
                  "validation.json")
SVG_NS = "{http://www.w3.org/2000/svg}"
ALLOWED_TAGS = {SVG_NS + tag for tag in ("svg", "title", "desc", "path")}
MAX_SVG_BYTES = 200_000


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _verify_svg(data: bytes, label: str) -> None:
    if not data or len(data) > MAX_SVG_BYTES:
        raise ValueError("Invalid SVG length: " + label)
    forbidden = (b"<!DOCTYPE", b"<!ENTITY", b"<image", b"data:image",
                 b"<script", b"<foreignObject", b"href=", b"url(")
    if any(token.lower() in data.lower() for token in forbidden):
        raise ValueError("Non-self-contained or unsafe SVG: " + label)
    root = ET.fromstring(data)
    if root.tag != SVG_NS + "svg":
        raise ValueError("Non-SVG root: " + label)
    if not root.attrib.get("viewBox"):
        raise ValueError("Missing viewBox: " + label)
    if any(elem.tag not in ALLOWED_TAGS for elem in root.iter()):
        raise ValueError("Unsupported SVG element: " + label)
    if not any(elem.tag == SVG_NS + "path" for elem in root.iter()):
        raise ValueError("Missing vector paths: " + label)


def _canonical_text_bytes(path: Path) -> bytes:
    """Restore GitHub LF bytes after a Windows git core.autocrlf checkout.

    Hashes are checked against the ORIGINAL exact LF-authored SVGs. We do not
    accept arbitrary content edits; normalizing CRLF is the only concession.
    """
    raw = path.read_bytes()
    if b"\r" in raw.replace(b"\r\n", b""):
        raise ValueError("Unexpected standalone CR byte in source " + path.name)
    return raw.replace(b"\r\n", b"\n")


def _loaded_pack() -> tuple[list[tuple[str, bytes, str]], dict, dict]:
    manifest_data = _canonical_text_bytes(BUNDLED / "metadata/asset-manifest.json")
    metadata = json.loads(manifest_data)
    if metadata.get("schema") != "forest-svg-kit-v1":
        raise ValueError("Wrong forest vector manifest")
    entries = metadata.get("assets") or []
    if len(entries) != 7:
        raise ValueError("Expected exactly 7 fixed vector assets")
    found = set()
    files = []
    for e in entries:
        rel = e.get("svg")
        if rel != "svg/" + str(e.get("assetId", "")).removeprefix("forest.svg.v1.") + ".svg":
            raise ValueError("Inconsistent asset ID and SVG path")
        name = Path(rel).name
        if name not in SVG_FILES or name in found:
            raise ValueError("Unknown/duplicate forest SVG: " + str(rel))
        found.add(name)
        b = _canonical_text_bytes(BUNDLED / "svg" / name)
        _verify_svg(b, name)
        sha = e.get("svgSha256")
        if digest(b) != sha or len(b) != e.get("svgBytes"):
            raise ValueError("Original forest SVG SHA/length mismatch: " + name)
        files.append(("svg/" + name, b, sha))
    if found != set(SVG_FILES):
        raise ValueError("Incomplete forest SVG atlas")
    files.append(("metadata/asset-manifest.json", manifest_data, digest(manifest_data)))
    for name in ("opening-hybrid-layout.json", "validation.json"):
        data = _canonical_text_bytes(BUNDLED / "metadata" / name)
        json.loads(data)
        files.append(("metadata/" + name, data, digest(data)))
    # A copy of the authored source notes; do not copy PNGs or invent pixels.
    readme = _canonical_text_bytes(BUNDLED / "README.md")
    files.append(("README.md", readme, digest(readme)))
    layout = json.loads((BUNDLED / "metadata/opening-hybrid-layout.json").read_text("utf-8"))
    if not layout.get("propsImmutable") or layout.get("worldPropCount") != 10:
        raise ValueError("Original forest scene world contract mismatch")
    return files, metadata, layout


def _paths(media_root: Path) -> tuple[Path, Path]:
    images = (media_root.resolve() / "images").resolve()
    target = images / "scene-packs" / "pastoral-forest" / "approach-b-v1"
    catalog = images / "_library" / "scene-pack-pastoral-forest-approach-b-v1.json"
    return target, catalog


def _copy_immutable(path: Path, data: bytes, sha: str) -> str:
    if path.is_symlink():
        raise ValueError("Existing asset symlink refused: " + path.name)
    if path.exists():
        if not path.is_file() or digest(path.read_bytes()) != sha:
            raise FileExistsError("Different file already at asset path: " + str(path))
        return "REUSED_IDENTICAL"
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".forest-svg-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    if digest(path.read_bytes()) != sha:
        raise RuntimeError("Host-mounted asset SHA mismatch: " + path.name)
    return "INSTALLED"


def _catalog(metadata: dict, layout: dict, files: list) -> dict:
    info = {rel:(sha,len(data)) for rel,data,sha in files}
    return {
        "schema": "FOREST_APPROACH_B_TRUE_SVG_SCENE_PACK_V1",
        "packId": PACK_ID,
        "collection": "pastoral-forest",
        "format": "TRUE_SVG_VECTOR_NO_RASTER_EMBEDDING",
        "source": "Committed GitHub original cutouts; source PNGs preserved in conversation archive",
        "sourceManifest": "scene-packs/" + PACK + "/metadata/asset-manifest.json",
        "openingLayout": "scene-packs/" + PACK + "/metadata/opening-hybrid-layout.json",
        "worldPropCount": layout["worldPropCount"],
        "camera": layout["openingCamera"],
        "assets": [{
            "id":a["assetId"],
            "path":"scene-packs/" + PACK + "/" + a["svg"],
            "sha256":a["svgSha256"],
            "bytes":info[a["svg"]][1],
            "viewBox":a["viewBox"],
            "tags":["cartoon","pastoral","forest","svg","editable","transparent"],
            "role":"vector-cutout",
        } for a in metadata["assets"]]
    }


def install(media_root: Path) -> dict:
    files, meta, layout = _loaded_pack()   # validate ALL before mutation
    root, catalog = _paths(media_root)
    entries = []
    for rel, b, sha in files:
        dst = root / rel
        status = _copy_immutable(dst, b, sha)
        entries.append({"relativePath": str(dst.relative_to(media_root.resolve())).replace("\\", "/"),
                        "sha256": sha, "bytes":len(b), "status":status})
    document = _catalog(meta, layout, files)
    serialized = (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf8")
    catalog_state = _copy_immutable(catalog, serialized, digest(serialized))
    return {
        "status":"READY","packId":PACK_ID,
        "installedRoot":str(root.relative_to(media_root.resolve())).replace("\\","/"),
        "catalogRelativePath":str(catalog.relative_to(media_root.resolve())).replace("\\","/"),
        "svgCount":len(SVG_FILES),"worldPropCount":layout["worldPropCount"],
        "files":entries,"catalogStatus":catalog_state,
        "allSvgSHA256Verified":True,"allVectorNoEmbeddedRaster":True,
        "videoRendered":False,
    }


def status(media_root: Path) -> dict:
    files, _, _ = _loaded_pack()
    root, catalog = _paths(media_root)
    checks = [{
        "relativePath":rel,
        "sha256":sha,
        "present":(root/rel).is_file(),
        "hashMatches":(root/rel).is_file() and not (root/rel).is_symlink()
          and digest((root/rel).read_bytes())==sha,
    } for rel,_,sha in files]
    return {
        "packId":PACK_ID,"status":"READY" if all(e["hashMatches"] for e in checks)
        and catalog.is_file() else "NOT_READY",
        "svgCount":len(SVG_FILES),"fileChecks":checks,
        "catalogPresent":catalog.is_file(),
    }


@router.post("/api/v1/media/scene-packs/pastoral-forest-approach-b-v1/install")
def install_route():
    try:
        return install(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except (FileExistsError, RuntimeError, ValueError, OSError, ET.ParseError) as e:
        raise HTTPException(409 if isinstance(e, FileExistsError) else 400, str(e)) from e


@router.get("/api/v1/media/scene-packs/pastoral-forest-approach-b-v1/status")
def status_route():
    try:
        return status(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except (RuntimeError, ValueError, OSError, ET.ParseError) as e:
        raise HTTPException(400, str(e)) from e
