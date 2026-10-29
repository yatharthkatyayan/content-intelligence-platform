"""Read-only Night City asset inventory and visual proof, restricted to generated/images/night city.

Diagnostic thumbnails exist only in the HTTP response; original artwork is never modified.
"""
from __future__ import annotations
import base64
from io import BytesIO
import hashlib
import os
from pathlib import Path
from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw, ImageOps

router = APIRouter()
PAGE_SIZE = 6
MAX_FILES = 120
SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def _root(media_root: Path) -> Path | None:
    images = (media_root.resolve() / "images").resolve()
    if not images.is_dir():
        return None
    for item in sorted(images.iterdir(), key=lambda p: p.name.casefold()):
        if item.is_symlink() or not item.is_dir():
            continue
        normalized = item.name.casefold().replace("-", " ").replace("_", " ")
        if " ".join(normalized.split()) == "night city":
            return item.resolve()
    return None


def _paths(root: Path) -> tuple[list[Path], bool]:
    found = []
    for path in sorted(root.rglob("*"), key=lambda p: p.as_posix().casefold()):
        if path.suffix.lower() not in SUFFIXES or path.is_symlink() or not path.is_file():
            continue
        if path.stat().st_size > 20 * 1024 * 1024:
            continue
        if any(parent.is_symlink() for parent in path.parents if parent != root):
            continue
        try:
            path.resolve().relative_to(root)
        except ValueError:
            continue
        found.append(path)
        if len(found) > MAX_FILES:
            return found[:MAX_FILES], True
    return found, False


def _preview(path: Path, root: Path) -> tuple[dict, Image.Image]:
    with Image.open(path) as img:
        img.verify()
    with Image.open(path) as img:
        size, mode = img.size, img.mode
        rgba = img.convert("RGBA")
        alpha = rgba.getchannel("A")
        bins = alpha.resize((64, 64), Image.Resampling.NEAREST).histogram()
        empty = round(sum(bins[:16]) / 4096, 4)
        opaque = round(sum(bins[240:]) / 4096, 4)
        extrema, bbox = alpha.getextrema(), alpha.getbbox()
        reduced = ImageOps.contain(rgba, (200, 130), Image.Resampling.LANCZOS)
        checker = Image.new("RGB", (200,130), (46,48,63))
        d = ImageDraw.Draw(checker)
        for y in range(0,130,14):
            for x in range(0,200,14):
                if (x//14 + y//14) % 2 == 0:
                    d.rectangle((x,y,x+13,y+13),fill=(86,88,102))
        checker.paste(reduced, ((200-reduced.width)//2,(130-reduced.height)//2), reduced)
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
    return {
        "filename": path.relative_to(root).as_posix(), "width": size[0], "height": size[1],
        "mode": mode, "sizeBytes": path.stat().st_size, "sha256": h.hexdigest(),
        "fractionTransparent": empty, "fractionOpaque": opaque,
        "alphaExtrema": list(extrema), "nonTransparentBoundingBox": list(bbox) if bbox else None,
    }, checker


def inspect_page(media_root: Path, page: int) -> dict:
    if type(page) is not int or not 0 <= page < 20:
        raise ValueError("Night City audit page must be 0..19")
    root = _root(media_root)
    if root is None:
        return {"status":"NIGHT_CITY_FOLDER_NOT_FOUND", "expected":"generated/images/night city",
                "totalFiles":0, "page":page, "files":[]}
    files, truncated = _paths(root)
    selected = files[page*PAGE_SIZE:(page+1)*PAGE_SIZE]
    canvas = Image.new("RGB",(648,340),(17,19,29))
    draw = ImageDraw.Draw(canvas)
    records = []
    for idx,path in enumerate(selected):
        try:
            rec,thumb = _preview(path,root)
        except (OSError, ValueError):
            records.append({"filename":path.relative_to(root).as_posix(),"error":"UNREADABLE_IMAGE"})
            continue
        records.append(rec)
        x,y=(idx%3)*216,(idx//3)*170
        canvas.paste(thumb,(x+8,y+4))
        draw.text((x+8,y+138),f"{page*6+idx+1:02d} {rec['filename'][:26]}",fill=(248,248,250))
        draw.text((x+8,y+151),f"{rec['width']}x{rec['height']} alpha0 {rec['fractionTransparent']:.2f}",fill=(183,192,220))
    buff=BytesIO()
    quality=55
    while True:
        buff.seek(0);buff.truncate()
        canvas.save(buff,format="JPEG",quality=quality,optimize=True)
        if buff.tell()<33000 or quality<=27:
            break
        quality-=7
    return {"status":"OK","root":"generated/images/"+root.name,
            "totalFiles":len(files),"truncated":truncated,"page":page,"pageSize":PAGE_SIZE,
            "pages":(len(files)+PAGE_SIZE-1)//PAGE_SIZE,"files":records,
            "previewMime":"image/jpeg",
            "previewBase64":base64.b64encode(buff.getvalue()).decode("ascii")}


@router.get("/api/v1/media/night-city/assets/page/{page}")
def night_city_asset_page(page: int):
    try:
        return inspect_page(Path(os.getenv("MEDIA_ROOT","/app/generated")),page)
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc


def inspect_ancient_runes_page(media_root: Path, page: int) -> dict:
    """Same read-only image/alpha visual audit for the selected Ancient Runes folder.

    This is intentionally restricted to an exact named local folder; it does not
    accept an arbitrary host path or modify any source artwork.
    """
    if type(page) is not int or not 0 <= page < 20:
        raise ValueError("Ancient Runes audit page must be 0..19")
    images = (media_root.resolve() / "images").resolve()
    root = None
    if images.is_dir():
        for item in sorted(images.iterdir(), key=lambda p: p.name.casefold()):
            if item.is_symlink() or not item.is_dir():
                continue
            normalized = " ".join(item.name.casefold().replace("-", " ").replace("_", " ").split())
            if normalized in ("ancient rune", "ancient runes"):
                root = item.resolve()
                break
    if root is None:
        return {"status":"ANCIENT_RUNES_FOLDER_NOT_FOUND",
                "expected":"generated/images/ancient rune(s)",
                "totalFiles":0, "page":page, "files":[]}

    files, truncated = _paths(root)
    selected = files[page*PAGE_SIZE:(page+1)*PAGE_SIZE]
    canvas = Image.new("RGB",(648,340),(17,19,29))
    draw = ImageDraw.Draw(canvas)
    records = []
    for idx, path in enumerate(selected):
        try:
            rec, thumb = _preview(path, root)
        except (OSError, ValueError):
            records.append({"filename":path.relative_to(root).as_posix(),
                            "error":"UNREADABLE_IMAGE"})
            continue
        records.append(rec)
        x,y=(idx%3)*216,(idx//3)*170
        canvas.paste(thumb,(x+8,y+4))
        draw.text((x+8,y+138),f"{page*6+idx+1:02d} {rec['filename'][:26]}",fill=(248,248,250))
        draw.text((x+8,y+151),f"{rec['width']}x{rec['height']} alpha0 {rec['fractionTransparent']:.2f}",fill=(183,192,220))
    buff=BytesIO()
    quality=55
    while True:
        buff.seek(0); buff.truncate()
        canvas.save(buff,format="JPEG",quality=quality,optimize=True)
        if buff.tell()<33000 or quality<=27:
            break
        quality-=7
    return {"status":"OK","root":"generated/images/"+root.name,
            "totalFiles":len(files),"truncated":truncated,"page":page,
            "pageSize":PAGE_SIZE,"pages":(len(files)+PAGE_SIZE-1)//PAGE_SIZE,
            "files":records,"previewMime":"image/jpeg",
            "previewBase64":base64.b64encode(buff.getvalue()).decode("ascii")}


@router.get("/api/v1/media/ancient-runes/assets/page/{page}")
def ancient_runes_asset_page(page: int):
    try:
        return inspect_ancient_runes_page(Path(os.getenv("MEDIA_ROOT","/app/generated")),page)
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc


# Generic reusable read-only inspection for any SINGLE DIRECT world folder.
# Name is a slug, not an arbitrary path: no traversal, absolute names or nested
# folders can be requested. Reuse the existing source-preserving QA primitives.
def inspect_world_page(media_root: Path, world: str, page: int) -> dict:
    import re
    if not isinstance(world, str) or not re.fullmatch(r"[a-z][a-z0-9-]{1,50}", world):
        raise ValueError("World must be a short lowercase scene slug")
    if type(page) is not int or not 0 <= page < 20:
        raise ValueError("World audit page must be 0..19")
    images = (media_root.resolve() / "images").resolve()
    root = None
    if images.is_dir():
        for item in sorted(images.iterdir(), key=lambda p: p.name.casefold()):
            if not item.is_dir() or item.is_symlink():
                continue
            slug = "-".join(item.name.lower().replace("_", " ").replace("-", " ").split())
            if slug == world:
                root = item.resolve()
                break
    if root is None:
        return {"status": "WORLD_IMAGE_FOLDER_NOT_FOUND", "expected": "generated/images/" + world,
                "totalFiles": 0, "page": page, "files": []}
    files, truncated = _paths(root)
    selected = files[page*PAGE_SIZE:(page+1)*PAGE_SIZE]
    canvas = Image.new("RGB", (648, 340), (17, 19, 29))
    draw = ImageDraw.Draw(canvas)
    records = []
    for idx, path in enumerate(selected):
        try:
            rec, thumb = _preview(path, root)
        except (OSError, ValueError):
            records.append({"filename": path.relative_to(root).as_posix(),
                            "error": "UNREADABLE_IMAGE"})
            continue
        records.append(rec)
        x, y = (idx % 3)*216, (idx // 3)*170
        canvas.paste(thumb, (x+8,y+4))
        draw.text((x+8,y+138),f"{page*PAGE_SIZE+idx+1:02d} {rec['filename'][:26]}",fill=(248,248,250))
        draw.text((x+8,y+151),f"{rec['width']}x{rec['height']} alpha0 {rec['fractionTransparent']:.2f}",fill=(183,192,220))
    buff = BytesIO()
    quality = 55
    while True:
        buff.seek(0);buff.truncate()
        canvas.save(buff,format="JPEG",quality=quality,optimize=True)
        if buff.tell()<33000 or quality<=27:
            break
        quality-=7
    return {"status": "OK", "root": "generated/images/" + root.name,
            "totalFiles": len(files), "truncated": truncated, "page": page,
            "pageSize": PAGE_SIZE, "pages": (len(files)+PAGE_SIZE-1)//PAGE_SIZE,
            "files": records, "previewMime": "image/jpeg",
            "previewBase64": base64.b64encode(buff.getvalue()).decode("ascii")}


@router.get("/api/v1/media/world-assets/{world}/page/{page}")
def world_asset_page(world: str, page: int):
    try:
        return inspect_world_page(Path(os.getenv("MEDIA_ROOT","/app/generated")),world,page)
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc
