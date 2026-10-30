"""Read-only visual audit and checksum-guarded filename repair for EP003 Batches 1–3.

Only direct subfolders of the owner-approved Episode 03 generated tree are allowed.
No recursive traversal, image generation, deletion, arbitrary paths or overwrites.
"""
from __future__ import annotations

import base64
import hashlib
import io
import re
import uuid
from pathlib import Path

from PIL import Image, ImageOps

from .derpy_episode03_references import RELATIVE_DIR, IMAGE_SUFFIXES, MAX_IMAGE_BYTES


def _root(generated_root: Path) -> Path:
    base = Path(generated_root).resolve()
    root = base / RELATIVE_DIR
    if root.is_symlink() or not root.is_dir() or not root.resolve().is_relative_to(base):
        raise ValueError("Episode 03 image folder absent or outside authorized mount")
    return root


def _batch_number(name: str) -> int | None:
    normalized = re.sub(r"[^a-z0-9]", "", name.casefold())
    for number, words in ((1, ("1", "01", "one")), (2, ("2", "02", "two")), (3, ("3", "03", "three"))):
        if normalized in {
            f"batch{x}" for x in words
        } | {f"batch{x}images" for x in words}:
            return number
    return None


def _folders(root: Path) -> dict[int, Path]:
    found: dict[int, Path] = {}
    for path in root.iterdir():
        if path.is_symlink() or not path.is_dir():
            continue
        number = _batch_number(path.name)
        if number is not None:
            if number in found:
                raise ValueError(f"Ambiguous multiple folders for Batch {number}")
            if not path.resolve().is_relative_to(root.resolve()):
                raise ValueError("Batch folder outside authorized root")
            found[number] = path
    return found


def _folder(generated_root: Path, batch: int) -> Path:
    if type(batch) is not int or batch not in (1, 2, 3):
        raise ValueError("Batch must be 1, 2 or 3")
    value = _folders(_root(generated_root)).get(batch)
    if value is None:
        raise ValueError(f"Batch {batch} folder not found")
    return value


def _images(folder: Path) -> list[Path]:
    return sorted(
        (
            path for path in folder.iterdir()
            if path.is_file() and not path.is_symlink()
            and path.suffix.lower() in IMAGE_SUFFIXES
            and 0 < path.stat().st_size <= MAX_IMAGE_BYTES
        ),
        key=lambda path: path.name.casefold(),
    )


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _thumb(path: Path, max_width: int, max_height: int) -> tuple[int, int, str]:
    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original)
        width, height = image.size
        image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        if image.mode == "RGBA":
            mat = Image.new("RGB", image.size, "#f8f5ed")
            mat.paste(image, mask=image.getchannel("A"))
            image = mat
        else:
            image = image.convert("RGB")
        output = io.BytesIO()
        image.save(output, "JPEG", quality=68, optimize=True)
    return width, height, base64.b64encode(output.getvalue()).decode("ascii")


def summary(generated_root: Path) -> dict:
    root = _root(generated_root)
    folders = _folders(root)
    return {
        "rootRelativeToGenerated": RELATIVE_DIR.as_posix(),
        "batches": [
            {
                "batch": b,
                "folderName": folder.name,
                "imageCount": len(_images(folder)),
                "filesAreOnlyDirectChildren": True,
            }
            for b, folder in sorted(folders.items())
        ],
        "readOnly": True,
    }


def page(generated_root: Path, batch: int, page_index: int) -> dict:
    if type(page_index) is not int or not 0 <= page_index <= 39:
        raise ValueError("Page must be 0..39")
    folder = _folder(generated_root, batch)
    files = _images(folder)
    if len(files) > 120:
        raise ValueError("Unexpected image count over 120")
    result = []
    for idx, path in enumerate(files[page_index * 4:(page_index + 1) * 4], page_index * 4):
        w, h, jpeg = _thumb(path, 260, 170)
        result.append({
            "index": idx, "fileName": path.name, "sha256": _sha(path),
            "sizeBytes": path.stat().st_size, "width": w, "height": h,
            "thumbnailJpegBase64": jpeg,
        })
    return {
        "batch": batch, "folderName": folder.name, "page": page_index,
        "pageSize": 4, "totalImageFiles": len(files),
        "files": result, "readOnly": True,
    }


def detail(generated_root: Path, batch: int, image_index: int) -> dict:
    if type(image_index) is not int or not 0 <= image_index <= 119:
        raise ValueError("Image index must be 0..119")
    folder = _folder(generated_root, batch)
    files = _images(folder)
    if image_index >= len(files):
        raise ValueError("Image index outside batch")
    path = files[image_index]
    w, h, jpeg = _thumb(path, 960, 600)
    return {
        "batch": batch, "imageIndex": image_index,
        "folderName": folder.name, "fileName": path.name,
        "width": w, "height": h, "sizeBytes": path.stat().st_size,
        "sha256": _sha(path), "previewJpegBase64": jpeg, "readOnly": True,
    }


def rename(generated_root: Path, batch: int, requests: list[dict]) -> dict:
    if not isinstance(requests, list) or not 1 <= len(requests) <= 30:
        raise ValueError("Must rename 1..30 identified files")
    folder = _folder(generated_root, batch)
    mappings = []
    sources = set()
    targets = set()
    for item in requests:
        if not isinstance(item, dict) or set(item) != {"from", "to", "expectedSha256"}:
            raise ValueError("Each mapping requires from, to, expectedSha256")
        old, new, expected = item["from"], item["to"], item["expectedSha256"]
        if (
            not isinstance(old, str) or not old or len(old) > 220
            or Path(old).name != old or any(x in old for x in ("/", "\\", ":"))
        ):
            raise ValueError("Invalid source basename")
        match = re.fullmatch(r"EP003-WW2-I(\d{3})-STILL-v02\.png", new) if isinstance(new, str) else None
        if match is None or not 1 <= int(match.group(1)) <= 120:
            raise ValueError("Destination must match an EP003 scene JSON output_file")
        if not isinstance(expected, str) or re.fullmatch(r"[0-9a-f]{64}", expected) is None:
            raise ValueError("Exact SHA256 is required")
        src, dest = folder / old, folder / new
        if old in sources or new in targets:
            raise ValueError("Duplicate source or destination")
        if not src.is_file() or src.is_symlink() or src.suffix.lower() != ".png":
            raise ValueError("Only existing non-symlink PNG images can be renamed")
        if src.stat().st_size > MAX_IMAGE_BYTES or _sha(src) != expected:
            raise ValueError(f"Source SHA mismatch: {old}")
        sources.add(old)
        targets.add(new)
        mappings.append((src, dest, expected))
    for _src, dest, _sha_value in mappings:
        if dest.exists() and dest.name not in sources:
            raise ValueError(f"Target occupied, refusing overwrite: {dest.name}")
    # Two-stage collision-safe swap with recovery of both committed and staged moves.
    staged: list[tuple[Path, Path, Path]] = []
    committed: list[tuple[Path, Path, Path]] = []
    try:
        for src, dst, expected in mappings:
            if src == dst:
                continue
            temp = folder / f".ep003-batch-{uuid.uuid4().hex}.tmp"
            src.rename(temp)
            staged.append((src, temp, dst))
        for src, temp, dst in staged:
            temp.rename(dst)
            committed.append((src, temp, dst))
    except Exception:
        for src, _temp, dst in reversed(committed):
            if dst.exists() and not src.exists():
                dst.rename(src)
        for src, temp, _dst in reversed(staged):
            if temp.exists() and not src.exists():
                temp.rename(src)
        raise
    return {
        "status": "RENAMED_AND_SHA_VERIFIED", "batch": batch,
        "folderName": folder.name,
        "renamedCount": sum(src != dst for src, dst, _ in mappings),
        "files": [
            {
                "from": src.name, "to": dst.name, "sha256": _sha(dst),
                "verified": _sha(dst) == expected,
            } for src, dst, expected in mappings
        ],
    }
