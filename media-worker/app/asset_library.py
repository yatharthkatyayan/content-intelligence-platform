"""Content Platform reusable original-image asset library.

Fixed, bounded, allowlisted migration: copy the owner's previously downloaded
PNG sources into semantic subdirectories without deleting/renaming the original
root files that historical render jobs and scripts still reference.

Hash verification prevents accidental replacement by a different upload with
the same browser-generated filename. JSON catalog is searchable by code or
read-only HTTP. The library stores real source pixels; no regeneration or API
calls to an external image model.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException
from PIL import Image

router = APIRouter()
IMAGE_LIBRARY_FORMAT = "CONTENT_IMAGE_ASSET_LIBRARY_V1"
CATALOG_RELATIVE_PATH = "_library/catalog.json"
MAX_FILE_BYTES = 20_000_000
EXPECTED_WIDTH_HEIGHT = (941, 1672)


@dataclass(frozen=True)
class ImageAsset:
    asset_id: str
    legacy_filename: str
    relative_path: str
    sha256: str
    description: str
    tags: tuple[str, ...]
    group: str
    scene_layer: int | None = None
    visual_role: str = "foreground overlay"


ASSETS = (
    ImageAsset("gothic-cathedral-foreground-red-drapery-ivy",
        "ChatGPT Image Oct 25, 2026, 01_18_30 AM.png",
        "scene-layers/gothic-cathedral/01-foreground-red-drapery-ivy.png",
        "f69683be994c6be40330ebc0d0cf725e27ff50a61e66df9c9cda9307a56bd139",
        "Torn red curtains with hanging foreground ivy, transparent center",
        ("fantasy", "cathedral", "curtain", "drapery", "foliage", "ivy", "foreground", "parallax", "transparent"),
        "gothic-cathedral", 1, "near foreground mask"),
    ImageAsset("gothic-cathedral-near-stone-arch-lanterns",
        "ChatGPT Image Oct 25, 2026, 01_19_13 AM.png",
        "scene-layers/gothic-cathedral/02-near-stone-arch-candle-lanterns.png",
        "8c3a37fb6b71dd49b250a16c8f18a73085c36a3986161f1f4a90825eb51ffa86",
        "Near stone archway with candles, near threshold and lanterns",
        ("fantasy", "cathedral", "stone", "archway", "lantern", "candle", "architecture", "parallax", "transparent"),
        "gothic-cathedral", 2, "architecture foreground"),
    ImageAsset("gothic-cathedral-hanging-lanterns-banners",
        "ChatGPT Image Oct 25, 2026, 01_19_20 AM.png",
        "scene-layers/gothic-cathedral/03-hanging-lanterns-chains-banners.png",
        "2a2fffaa1f7e0dba34e700c60f13661630e6386185a3d150d131380cb217887f",
        "Suspended lanterns, chains and hanging decorative banners",
        ("fantasy", "lantern", "chain", "banner", "hanging", "props", "lighting", "transparent"),
        "gothic-cathedral", 3, "hanging props"),
    ImageAsset("gothic-cathedral-hooded-statues-columns",
        "ChatGPT Image Oct 25, 2026, 01_19_26 AM.png",
        "scene-layers/gothic-cathedral/04-hooded-stone-statues-columns.png",
        "1c7b77f95112c337a8d7c3e51d27a7db949ba4b769ab29793da062437e69f444",
        "Left and right hooded stone statues with Gothic columns",
        ("fantasy", "statue", "stone", "character", "hooded", "columns", "gothic", "architecture", "transparent"),
        "gothic-cathedral", 4, "midground architectural props"),
    ImageAsset("gothic-cathedral-courtyard-stairs-trees",
        "ChatGPT Image Oct 25, 2026, 01_19_31 AM.png",
        "scene-layers/gothic-cathedral/05-mid-courtyard-stairs-trees-candles.png",
        "ee5f7ce44c69a41606d3377cc3f5c3841aaeb193962efb190448d261f368eb59",
        "Inner courtyard, Gothic stairs, dark trees and small candles",
        ("fantasy", "stairs", "courtyard", "stone", "trees", "candle", "environment", "transparent"),
        "gothic-cathedral", 5, "interior environment"),
    ImageAsset("gothic-cathedral-distant-ruined-arch",
        "ChatGPT Image Oct 25, 2026, 01_19_38 AM.png",
        "scene-layers/gothic-cathedral/06-distant-ruined-gothic-arch.png",
        "b963f631715b780c1027d6c113e9a4b23b328b1f264bccce6e4bd79015767333",
        "Distant Gothic ruined stone arch framing moonlit landscape",
        ("fantasy", "stone", "gothic", "arch", "ruin", "landscape", "framing", "transparent"),
        "gothic-cathedral", 6, "far architectural framing"),
    ImageAsset("gothic-cathedral-moonlit-castle-lake-background",
        "ChatGPT Image Oct 25, 2026, 01_19_44 AM.png",
        "scene-layers/gothic-cathedral/07-background-moonlit-castle-lake.png",
        "e82ba7d88a6f185c492774bc00a580f787e5d736c46ac0bf43c01795bf97f405",
        "Opaque far plate: moonlit castle, lake, mountain and sky",
        ("fantasy", "moon", "night", "castle", "lake", "sky", "background", "landscape", "opaque"),
        "gothic-cathedral", 7, "full-screen background"),
    ImageAsset("chrome-number-word-one",
        "ChatGPT Image Oct 25, 2026, 02_03_43 AM.png",
        "typography/number-words/chrome/one.png",
        "a62c8be77ff2e32987b5d4849d1a00e6397c82f4d2392217146d7792d3d06554",
        "Chrome silver 3D-style uppercase ONE word, transparent background",
        ("one", "number", "word", "typography", "chrome", "silver", "letter", "title", "transparent"),
        "chrome-number-words", 1, "chrome title overlay"),
    ImageAsset("chrome-number-word-two",
        "ChatGPT Image Oct 25, 2026, 02_03_53 AM.png",
        "typography/number-words/chrome/two.png",
        "8549c4ffe7325e12e02d9ed84487fe496afde2272655edfbce402578c46b319a",
        "Chrome silver 3D-style uppercase TWO word, transparent background",
        ("two", "number", "word", "typography", "chrome", "silver", "letter", "title", "transparent"),
        "chrome-number-words", 2, "chrome title overlay"),
    ImageAsset("chrome-number-word-three",
        "ChatGPT Image Oct 25, 2026, 02_04_00 AM.png",
        "typography/number-words/chrome/three.png",
        "3eced896b671d7899f4532cdaba56a68927310c8f79661f28054dba0376968ce",
        "Chrome silver 3D-style uppercase THREE word, transparent background",
        ("three", "number", "word", "typography", "chrome", "silver", "letter", "title", "transparent"),
        "chrome-number-words", 3, "chrome title overlay"),
    ImageAsset("chrome-number-word-four",
        "ChatGPT Image Oct 25, 2026, 02_04_07 AM.png",
        "typography/number-words/chrome/four.png",
        "7e722588dca4658eec1e728247e016894cda8e0178c2a7f117639f6e53e8f179",
        "Chrome silver 3D-style uppercase FOUR word, transparent background",
        ("four", "number", "word", "typography", "chrome", "silver", "letter", "title", "transparent"),
        "chrome-number-words", 4, "chrome title overlay"),
    ImageAsset("chrome-number-word-five",
        "ChatGPT Image Oct 25, 2026, 02_04_13 AM.png",
        "typography/number-words/chrome/five.png",
        "e2fcf95d7701c6f1a20f7e61cc93894faec8fe047e8b5e2a352aeb9507a182a7",
        "Chrome silver 3D-style uppercase FIVE word, transparent background",
        ("five", "number", "word", "typography", "chrome", "silver", "letter", "title", "transparent"),
        "chrome-number-words", 5, "chrome title overlay"),
    ImageAsset("chrome-number-word-six",
        "ChatGPT Image Oct 25, 2026, 02_04_20 AM.png",
        "typography/number-words/chrome/six.png",
        "d612f62a9362972cd6a2471c2ccdeec52018fe7ae5ad26903bc1f48a47b2fb24",
        "Chrome silver 3D-style uppercase SIX word, transparent background",
        ("six", "number", "word", "typography", "chrome", "silver", "letter", "title", "transparent"),
        "chrome-number-words", 6, "chrome title overlay"),
    ImageAsset("chrome-number-word-seven",
        "ChatGPT Image Oct 25, 2026, 02_04_25 AM.png",
        "typography/number-words/chrome/seven.png",
        "b7cae5f26b081297d709cf432f6be8b6b034840d8c44cfedbe109ca4186023e6",
        "Chrome silver 3D-style uppercase SEVEN word, transparent background",
        ("seven", "number", "word", "typography", "chrome", "silver", "letter", "title", "transparent"),
        "chrome-number-words", 7, "chrome title overlay"),
)

LEGACY_BY_NAME = {a.legacy_filename: a for a in ASSETS}


def validate_registry():
    """Fail closed on malformed positional asset definitions or duplicates."""
    if len(ASSETS) != 14 or len(LEGACY_BY_NAME) != len(ASSETS):
        raise ValueError("Asset library must have fourteen unique pinned originals")
    paths, ids = set(), set()
    for entry in ASSETS:
        if not isinstance(entry.sha256, str) or len(entry.sha256) != 64 or any(
                ch not in "0123456789abcdef" for ch in entry.sha256):
            raise ValueError("Bad SHA256 definition for asset: " + str(entry.asset_id))
        if not isinstance(entry.tags, tuple) or not all(
                isinstance(tag, str) and tag for tag in entry.tags):
            raise ValueError("Invalid searchable asset tags")
        if not isinstance(entry.group, str) or not entry.group:
            raise ValueError("Missing asset collection")
        if not isinstance(entry.description, str) or not entry.description:
            raise ValueError("Missing asset description")
        if not isinstance(entry.relative_path,str) or not entry.relative_path.endswith(".png"):
            raise ValueError("Invalid canonical PNG asset name")
        if Path(entry.relative_path).is_absolute() or ".." in Path(entry.relative_path).parts:
            raise ValueError("Unsafe canonical relative asset path")
        if entry.relative_path in paths or entry.asset_id in ids:
            raise ValueError("Duplicate semantic asset path/id")
        paths.add(entry.relative_path)
        ids.add(entry.asset_id)



def _sha256(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def _owned_images_root(media_root: Path) -> Path:
    return (media_root.resolve() / "images").resolve()


def _validate_copy(path: Path, expected_sha: str):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Image library source/copy missing or is a symlink")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError("Image exceeds library safety size limit")
    if _sha256(path) != expected_sha:
        raise ValueError("Image hash mismatch: " + path.name)
    with Image.open(path) as image:
        if image.format != "PNG" or image.size != EXPECTED_WIDTH_HEIGHT:
            raise ValueError("Expected original 941x1672 PNG art")
        mode = image.mode
        alpha_present = image.convert("RGBA").getchannel("A").getextrema()[0] < 255
    return {"width": image.width, "height": image.height,
            "mode": mode, "hasTransparency": alpha_present}


def resolve_library_asset(media_root: Path, legacy_filename: str,
                          expected_sha: str) -> Path:
    """Prefer organized semantic path, but fall back for nonmigrated workers.

    Consumers retain original SHA pins and filenames in code. This resolver
    adds a stable descriptive asset path without invalidating old presets.
    """
    root = _owned_images_root(media_root)
    entry = LEGACY_BY_NAME.get(legacy_filename)
    if entry is None or entry.sha256 != expected_sha:
        raise ValueError("Unregistered or changed original library asset")
    canonical = root / entry.relative_path
    if canonical.is_file() and not canonical.is_symlink():
        _validate_copy(canonical, expected_sha)
        return canonical
    old = root / legacy_filename
    _validate_copy(old, expected_sha)
    return old


def _catalog_entry(a: ImageAsset, details: dict) -> dict:
    return {
        "id": a.asset_id,
        "path": a.relative_path,
        "legacyFilename": a.legacy_filename,
        "sha256": a.sha256,
        "description": a.description,
        "tags": list(a.tags),
        "collection": a.group,
        "sceneLayer": a.scene_layer,
        "visualRole": a.visual_role,
        "width": details["width"],
        "height": details["height"],
        "imageMode": details["mode"],
        "hasTransparency": details["hasTransparency"],
        "origin": "Owner-downloaded original AI-generated scene artwork",
        "reuseNotes": "Check scene fit, alpha edges and usage rights before publication",
    }


def _unknown_root_images(root: Path) -> list[str]:
    known = set(LEGACY_BY_NAME)
    names = []
    for file in sorted(root.iterdir(), key=lambda p: p.name.casefold()):
        if not file.is_file() or file.is_symlink():
            continue
        if file.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
            if file.name not in known:
                names.append(file.name)
    return names[:100]


def organize_image_library(media_root: Path) -> dict:
    """Idempotent safe byte-for-byte copy and write a persistent index.

    No pre-existing image is deleted, moved, renamed or overwritten.
    All 14 known originals must pass fingerprint and geometry checks before
    any categorized copy is published.
    """
    validate_registry()
    root = _owned_images_root(media_root)
    if not root.is_dir():
        raise ValueError("generated/images directory missing")
    verified = []
    for entry in ASSETS:
        src = root / entry.legacy_filename
        dst = root / entry.relative_path
        preferred = src if src.exists() else dst
        details = _validate_copy(preferred, entry.sha256)
        if dst.exists():
            _validate_copy(dst, entry.sha256)
        verified.append((entry, preferred, dst, details))

    catalog = root / CATALOG_RELATIVE_PATH
    if catalog.is_symlink():
        raise ValueError("Refusing symlink library catalog")
    catalog.parent.mkdir(parents=True, exist_ok=True)
    installed, retained = [], []
    for asset, src, target, _ in verified:
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            retained.append(asset.relative_path)
            continue
        # atomic staging and digest validation, no writes outside owned images
        fd, tmp_name = tempfile.mkstemp(prefix=".asset-staging-", suffix=".png",
                                        dir=target.parent)
        os.close(fd)
        tmp = Path(tmp_name)
        try:
            shutil.copyfile(src, tmp)
            _validate_copy(tmp, asset.sha256)
            if target.exists():
                _validate_copy(target, asset.sha256)
                retained.append(asset.relative_path)
            else:
                os.replace(tmp, target)
                installed.append(asset.relative_path)
        finally:
            tmp.unlink(missing_ok=True)

    entries = [_catalog_entry(a, details) for a, _, _, details in verified]
    manifest = {
        "format": IMAGE_LIBRARY_FORMAT,
        "baseDirectory": "generated/images",
        "catalogPath": CATALOG_RELATIVE_PATH,
        "assetCount": len(entries),
        "collections": ["scene-layers/gothic-cathedral",
                        "typography/number-words/chrome"],
        "assets": entries,
        "unclassifiedRootImages": _unknown_root_images(root),
        "legacyRootCompatibilityPreserved": True,
        "futureCategories": ["props/foliage/falling-leaves",
                             "props/objects", "props/particles",
                             "backgrounds", "characters", "effects"],
        "generationPolicy": "Search catalog and reuse first; create only when no suitable asset exists",
        "destructiveOperations": False,
    }
    fd, tmp_name = tempfile.mkstemp(prefix=".asset-catalog-",suffix=".json",
                                    dir=catalog.parent)
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        tmp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+"\n",encoding="utf-8")
        os.replace(tmp,catalog)
    finally:
        tmp.unlink(missing_ok=True)
    return {
        "status": "ORGANIZED",
        "assetCount": len(entries),
        "installed": installed,
        "verifiedExisting": retained,
        "catalog": str(catalog.relative_to(root)),
        "unclassifiedRootImages": manifest["unclassifiedRootImages"],
        "legacyRootCompatibilityPreserved": True,
        "assets": entries,
    }


def read_image_library(media_root: Path, query: Optional[str] = None) -> dict:
    root = _owned_images_root(media_root)
    index = root / CATALOG_RELATIVE_PATH
    if index.is_symlink() or not index.is_file():
        return {"status": "UNINITIALIZED", "assets": [],
                "catalogPath": CATALOG_RELATIVE_PATH}
    info = json.loads(index.read_text(encoding="utf-8"))
    if info.get("format") != IMAGE_LIBRARY_FORMAT:
        raise ValueError("Unsupported image library index")
    term = (query or "").strip().lower()
    if term:
        if len(term) > 100 or any(c in term for c in "\\/\x00"):
            raise ValueError("Invalid asset search")
        entries = [x for x in info["assets"] if term in " ".join([
            x["id"], x["path"], x["description"],
            x["collection"], x["visualRole"], *x["tags"]]).lower()]
    else:
        entries = info["assets"]
    return {"status": "READY", "count": len(entries), "query": term,
            "catalogPath": CATALOG_RELATIVE_PATH, "assets": entries,
            "unclassifiedRootImages": info.get("unclassifiedRootImages",[]),
            "legacyRootCompatibilityPreserved":
                info.get("legacyRootCompatibilityPreserved",False)}


@router.post("/api/v1/media/asset-library/organize")
def organize_original_images():
    try:
        return organize_image_library(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/api/v1/media/asset-library/catalog")
def list_image_assets():
    try:
        return read_image_library(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=400, detail="Could not read asset catalog") from exc
