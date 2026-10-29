"""Bounded, hash-guarded Episode 003 reference-image readback and rename.

Scope is exactly one owner-selected generated subtree. No arbitrary paths, no
delete, no overwrites, no generated imagery. This is not an image generator.
"""
from __future__ import annotations

import base64
import hashlib
import io
import re
from pathlib import Path

from PIL import Image, ImageOps

RELATIVE_DIR = Path("derpy-meme-images") / "timeline changing events" / "episode 03 - europe group chat"
ALLOWED_TARGET_IDS = frozenset("""
LEADER_HITLER_1930S LEADER_CHAMBERLAIN_1938 LEADER_DALADIER_1938
LEADER_STALIN_1939 LEADER_MUSSOLINI_1938
COUNTRY_GERMANY_WEIMAR_1919_1932 COUNTRY_GERMANY_NAZI_1935_1939
COUNTRY_BRITAIN_1930S COUNTRY_FRANCE_1930S COUNTRY_POLAND_1939
COUNTRY_CZECHOSLOVAKIA_1938 COUNTRY_AUSTRIA_1938
COUNTRY_SOVIET_UNION_1939 COUNTRY_JAPAN_1937 COUNTRY_CHINA_1937
PROP_BLANK_GROUP_CHAT PROP_VERSAILLES_TREATY PROP_MONEY_AND_FACTORY
PROP_MUNICH_TABLE PROP_SOVIET_PACT
""".split())
ALLOWED_TARGETS = frozenset(f"EP003-REF-{name}-v02.png" for name in ALLOWED_TARGET_IDS)
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
MAX_IMAGE_BYTES = 25_000_000


def _root(generated_root: Path) -> Path:
    base = Path(generated_root).resolve()
    folder = base / RELATIVE_DIR
    if folder.is_symlink() or not folder.is_dir() or not folder.resolve().is_relative_to(base):
        raise ValueError("Episode 03 image folder absent or outside authorized mount")
    return folder


def _images(root: Path) -> list[Path]:
    files = [
        item for item in root.iterdir()
        if item.is_file() and not item.is_symlink()
        and item.suffix.lower() in IMAGE_SUFFIXES
        and 0 < item.stat().st_size <= MAX_IMAGE_BYTES
    ]
    return sorted(files, key=lambda p: p.name.casefold())


def _sha(path: Path) -> str:
    hash_value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hash_value.update(chunk)
    return hash_value.hexdigest()


def page(generated_root: Path, page_index: int) -> dict:
    if type(page_index) is not int or not 0 <= page_index <= 19:
        raise ValueError("Page must be 0..19")
    folder = _root(generated_root)
    files = _images(folder)
    total = len(files)
    if total > 80:
        raise ValueError("Unexpected count above 80: inspect folder organization first")
    result = []
    for index, path in enumerate(files[page_index*4:(page_index+1)*4], page_index*4):
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im)
            width, height = im.size
            im.thumbnail((260, 170), Image.Resampling.LANCZOS)
            if im.mode == "RGBA":
                matte = Image.new("RGB", im.size, "#f7f1e4")
                matte.paste(im, mask=im.getchannel("A"))
                im = matte
            else:
                im = im.convert("RGB")
            buff = io.BytesIO()
            im.save(buff, format="JPEG", quality=64, optimize=True)
        result.append({
            "index": index,
            "fileName": path.name,
            "sha256": _sha(path),
            "sizeBytes": path.stat().st_size,
            "width": width,
            "height": height,
            "thumbnailJpegBase64": base64.b64encode(buff.getvalue()).decode("ascii"),
        })
    return {
        "rootRelativeToGenerated": RELATIVE_DIR.as_posix(),
        "page": page_index,
        "pageSize": 4,
        "totalImageFiles": total,
        "files": result,
        "referenceNamesAllowed": sorted(ALLOWED_TARGETS),
        "readOnly": True,
    }


def rename(generated_root: Path, requests: list[dict]) -> dict:
    if not isinstance(requests, list) or not 1 <= len(requests) <= 20:
        raise ValueError("Rename batch must have 1..20 exact identified files")
    folder = _root(generated_root)
    old_names, new_names = [], []
    source_paths, targets = [], []
    for row in requests:
        if not isinstance(row, dict) or set(row) != {"from", "to", "expectedSha256"}:
            raise ValueError("Every mapping needs exactly from, to, expectedSha256")
        old, new, expected = row["from"], row["to"], row["expectedSha256"]
        if not isinstance(old, str) or Path(old).name != old or not old or len(old) > 220:
            raise ValueError("Invalid source basename")
        if old in {".", ".."} or any(ch in old for ch in ("/", "\\", ":")):
            raise ValueError("Source cannot include a path")
        if new not in ALLOWED_TARGETS:
            raise ValueError("Destination is not a canonical Episode 03 reference PNG")
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError("Exact source SHA256 required")
        src, dest = folder / old, folder / new
        if not src.is_file() or src.is_symlink() or src.suffix.lower() != ".png":
            raise ValueError("Only existing non-symlink PNG originals may be renamed")
        if src.stat().st_size > MAX_IMAGE_BYTES or _sha(src) != expected:
            raise ValueError("Source hash mismatch or size limit exceeded")
        old_names.append(old)
        new_names.append(new)
        source_paths.append(src)
        targets.append(dest)
    if len(set(old_names)) != len(old_names) or len(set(new_names)) != len(new_names):
        raise ValueError("Duplicate source or target in rename request")
    for target in targets:
        if target.exists() and target.name not in old_names:
            raise ValueError(f"Destination occupied; refusing overwrite: {target.name}")
    # Avoid partial rename if a destination is occupied, including target swaps.
    # Stage into same-directory hidden names; any failure recovers originals.
    import uuid
    staged = {}
    try:
        for src in source_paths:
            temp = folder / f".ep003-rename-{uuid.uuid4().hex}.tmp"
            src.rename(temp)
            staged[src] = temp
        for src, dst in zip(source_paths, targets):
            staged[src].rename(dst)
    except Exception:
        for src, temp in staged.items():
            if temp.exists() and not src.exists():
                temp.rename(src)
        raise
    return {
        "renamedCount": len(source_paths),
        "relativeFolder": RELATIVE_DIR.as_posix(),
        "renamed": [
            {"from": src.name, "to": target.name, "sha256": _sha(target), "verified": _sha(target) == req["expectedSha256"]}
            for src, target, req in zip(source_paths, targets, requests)
        ],
        "status": "RENAMED_AND_SHA_VERIFIED",
    }
