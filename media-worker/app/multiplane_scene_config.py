"""Generic, data-only PNG/SVG cutout registration at a fixed initial camera.

Uses the existing pinhole/camera-facing world XY projector; never regenerates
or extracts cutouts and never changes source artwork. One endpoint and schema
serve scenery, rocks, trees, people, and any future source cutout.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

from PIL import Image

from . import forest_approach_b_camera_v1 as projector
from .forest_v2_reference_alignment import _immutable

VERSION = "CONFIGURABLE_MULTIPLANE_PNG_SVG_V1"
SCENES = Path("images/scene-renders/configurable-multiplane-v1")
MAX_ASSET_BYTES = 16_000_000
MAX_CANVAS = 4096
MAX_LAYERS = 48
MAX_PIXELS_PER_SOURCE = 20_000_000
REVISION_RE = re.compile(r"scene-[a-z0-9][a-z0-9-]{1,54}$")
ID_RE = re.compile(r"[a-z][a-z0-9_-]{0,63}$")
SHA_RE = re.compile(r"[0-9a-f]{64}$")
SVG_NS = "{http://www.w3.org/2000/svg}"
XLINK_HREF = "{http://www.w3.org/1999/xlink}href"
URL_REFERENCE = re.compile(r"url\s*\(\s*([^)]*)\)", flags=re.I)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json(data: object) -> bytes:
    return (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf8")


def _number(value, name: str, low: float, high: float) -> float:
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(name + " must be a finite number")
    if not low <= float(value) <= high:
        raise ValueError(name + " outside supported range")
    return float(value)


def _revision(value) -> str:
    if not isinstance(value, str) or not REVISION_RE.fullmatch(value):
        raise ValueError("Revision must use scene- followed by safe lower-case slug")
    return value


def _source(root: Path, item: dict) -> tuple[bytes, str, Path]:
    if not isinstance(item, dict) or not {"asset", "sha256"} <= set(item):
        raise ValueError("Each asset must have a relative asset and SHA256")
    if set(item) - {"asset", "sha256", "rasterSize"}:
        raise ValueError("Unexpected source asset fields")
    name, expected = item["asset"], item["sha256"]
    if not isinstance(name, str) or not name or not isinstance(expected, str) or not SHA_RE.fullmatch(expected):
        raise ValueError("Asset name or pinned 64-digit SHA invalid")
    if "\\" in name or ":" in name or len(name) > 280:
        raise ValueError("Only relative Windows-image-library POSIX paths allowed")
    rel = PurePosixPath(name)
    if rel.is_absolute() or any(c in ("..", ".", "") for c in rel.parts):
        raise ValueError("Asset must not traverse or escape the Windows image library")
    if rel.suffix.lower() not in (".png", ".svg"):
        raise ValueError("Only PNG and SVG cutouts supported")
    images_root = (root.resolve() / "images")
    path = images_root.joinpath(*rel.parts)
    if any(part.is_symlink() for part in (images_root, *[images_root.joinpath(*rel.parts[:n]) for n in range(1,len(rel.parts)+1)])):
        raise ValueError("Symlink source paths are prohibited")
    if not path.is_file() or path.stat().st_size > MAX_ASSET_BYTES:
        raise ValueError("Source absent/oversize: " + name)
    raw = path.read_bytes()
    if _sha(raw) != expected:
        raise ValueError("Source asset checksum mismatch: " + name)
    return raw, rel.suffix.lower(), path


def _svg_safe(raw: bytes):
    """Allow self-contained vectors and embedded base64 raster images only."""
    low = raw.lower()
    if any(t in low for t in (b"<!doctype", b"<!entity", b"<![cdata[", b"<script", b"<foreignobject", b"@import", b"javascript:", b"file:", b"http:", b"https:")):
        raise ValueError("SVG references/scripting/doc types not permitted")
    try:
        doc = ET.fromstring(raw)
    except ET.ParseError as err:
        raise ValueError("Invalid SVG XML") from err
    if doc.tag != SVG_NS + "svg":
        raise ValueError("SVG root element required")
    for element in doc.iter():
        tag = element.tag.lower()
        if any(t in tag for t in ("script", "foreignobject", "iframe")):
            raise ValueError("Active SVG elements forbidden")
        for k,v in element.attrib.items():
            if k.lower().split("}")[-1].startswith("on"):
                raise ValueError("SVG event handlers forbidden")
            if k in ("href", XLINK_HREF) or k.lower().endswith("}href"):
                if not (v.startswith("#") or
                        (v.startswith("data:image/png;base64,") and len(v) < 5_000_000) or
                        (v.startswith("data:image/jpeg;base64,") and len(v) < 5_000_000)):
                    raise ValueError("SVG may reference only local IDs or embedded PNG/JPEG")
            for url in URL_REFERENCE.findall(v):
                if not url.strip().strip("\"'").startswith("#"):
                    raise ValueError("External SVG CSS URL blocked")
        if element.text:
            for url in URL_REFERENCE.findall(element.text):
                if not url.strip().strip("\"'").startswith("#"):
                    raise ValueError("External SVG style URL blocked")


def _image(raw: bytes, kind: str, item: dict) -> Image.Image:
    if kind == ".png":
        if item.get("rasterSize") is not None:
            raise ValueError("PNG rasterization size is intrinsic; set layer pose size")
        with Image.open(io.BytesIO(raw)) as opened:
            if opened.format != "PNG" or opened.width*opened.height > MAX_PIXELS_PER_SOURCE:
                raise ValueError("PNG source format or pixel count invalid")
            opened.load()
            return opened.convert("RGBA")
    _svg_safe(raw)
    raster = item.get("rasterSize")
    if (not isinstance(raster, list) or len(raster)!=2 or
        any(type(n) is not int or n < 1 or n > MAX_CANVAS for n in raster) or
        raster[0]*raster[1]>MAX_PIXELS_PER_SOURCE):
        raise ValueError("SVG requires rasterSize [width,height] between 1..4096")
    # CairoSVG rasterizes original vector geometry; it never substitutes art.
    # XML and URI checks above prohibit external resources/network access.
    import cairosvg
    png = cairosvg.svg2png(bytestring=raw, output_width=raster[0],
                           output_height=raster[1], unsafe=False)
    with Image.open(io.BytesIO(png)) as im:
        im.load()
        if im.size != tuple(raster):
            raise ValueError("SVG rasterization dimensions inconsistent")
        return im.convert("RGBA")


def _layer_world(item: dict, size: tuple[int,int], canvas: tuple[int,int]):
    if not isinstance(item, dict) or set(item) != {"id", "asset", "sha256", "z", "pose"} and set(item) != {"id", "asset", "sha256", "z", "pose", "rasterSize"}:
        raise ValueError("Layer schema: id, asset, sha256, z, pose; SVG adds rasterSize")
    if not isinstance(item["id"], str) or not ID_RE.fullmatch(item["id"]):
        raise ValueError("Layer id must be lower-case slug")
    z = _number(item["z"], "z", 0.25, 5000)
    pose = item["pose"]
    if not isinstance(pose, dict):
        raise ValueError("Layer pose must be an object")
    if set(pose)=={"screenX","screenY","scaleX","scaleY"}:
        sx=_number(pose["scaleX"],"scaleX",0.01,15)
        sy=_number(pose["scaleY"],"scaleY",0.01,15)
        px=_number(pose["screenX"],"screenX",-10000,10000)
        py=_number(pose["screenY"],"screenY",-10000,10000)
        w,h=size[0]*sx,size[1]*sy
        x,y=(px+w/2-canvas[0]/2)*z/_focal(canvas),(canvas[1]/2-py-h/2)*z/_focal(canvas)
        origin = {"screenX":px, "screenY":py,"scaleX":sx,"scaleY":sy}
    elif set(pose)=={"x","y","width","height"}:
        x=_number(pose["x"],"x",-10000,10000)
        y=_number(pose["y"],"y",-10000,10000)
        w=_number(pose["width"],"width",0.001,10000)
        h=_number(pose["height"],"height",0.001,10000)
        origin={"x":x,"y":y,"width":w,"height":h}
    else:
        raise ValueError("Pose must be screenX/Y plus scaleX/Y OR world x/y/width/height")
    return z,x,y,w,h,origin


def _focal(canvas):
    return projector.FOCAL_REF * canvas[0] / projector.REF_W


def _spec(root: Path, payload: dict):
    if not isinstance(payload,dict) or set(payload) not in ({"revision","canvas","layers"},{"revision","canvas","layers","background"}):
        raise ValueError("Generic scene accepts only revision, canvas, layers, optional background")
    rev = _revision(payload["revision"])
    dims=payload["canvas"]
    if (not isinstance(dims,list) or len(dims)!=2 or
        any(type(v) is not int or v<64 or v>MAX_CANVAS for v in dims) or
        dims[0]*dims[1] > MAX_PIXELS_PER_SOURCE):
        raise ValueError("Canvas must be bounded [width,height]")
    size=tuple(dims)
    items=payload["layers"]
    if not isinstance(items,list) or not 1<=len(items)<=MAX_LAYERS:
        raise ValueError("Scene requires 1..48 cutouts")
    background = payload.get("background")
    base = Image.new("RGBA",size,(0,0,0,0))
    bg_info=None
    if background is not None:
        if not isinstance(background,dict) or set(background) != {"asset","sha256"}:
            raise ValueError("Background only supports pinned image asset and SHA256")
        raw,kind,_=_source(root,background)
        if kind!=".png":
            raise ValueError("Background must be an opaque PNG")
        base = _image(raw,kind,background)
        if base.size != size or base.getchannel("A").getextrema() != (255,255):
            raise ValueError("Background dimensions/opacity must match canvas")
        bg_info={"asset":background["asset"],"sha256":background["sha256"]}
    layers=[];ids=set()
    for index,item in enumerate(items):
        raw,kind,_=_source(root,item)
        rgba = _image(raw,kind,item)
        z,x,y,w,h,origin = _layer_world(item, rgba.size, size)
        if item["id"] in ids: raise ValueError("Duplicate layer ID")
        ids.add(item["id"])
        if w > 2e4 or h > 2e4: raise ValueError("Overlarge transformed cutout")
        quad=projector.Prop(item["id"],item["asset"],z,x,y,w,h,rgba)
        metadata={"id":item["id"],"asset":item["asset"],"sha256":item["sha256"],
                  "kind":kind.removeprefix(".").upper(),
                  "sourcePixels":[rgba.width,rgba.height],"z":z,
                  "worldXYZ":[x,y,z],"worldWidthHeight":[w,h],
                  "pose":origin,"originalCutoutUnmodified":True}
        layers.append((quad,metadata,index))
    return rev,size,base,bg_info,layers


def _render_scene(root: Path, payload: dict):
    rev,size,base,bg_info,layers=_spec(root,payload)
    ordered=sorted(layers,key=lambda pair:(-pair[0].z,pair[2]))
    cam=projector.Camera(0.,0.,0.)
    for prop,_,_ in ordered:
        projector._composite_quad(base,prop.rgba,projector._vertical(prop),cam,size)
    return rev,base,bg_info,[meta for _,meta,_ in ordered]


def render(root: Path, payload: dict):
    root=root.resolve()
    revision,image,background,world = _render_scene(root,payload)
    out=root/SCENES/revision
    buf=io.BytesIO()
    image.save(buf,format="PNG",optimize=True)
    png=buf.getvalue()
    _immutable(out/"opening.png",png)
    record={"schema":VERSION,"revision":revision,"canvas":payload["canvas"],
            "cameraXYZ":[0,0,0],"cameraRotationDegrees":[0,0,0],
            "projection":"EXISTING_PINHOLE_WORLD_XY_QUADS",
            "background":background,"layers":world,"layerCount":len(world),
            "poseSpec":payload,"outputSHA256":_sha(png),
            "originalSourcesUnchanged":True,"artisticApproved":False}
    _immutable(out/"world-scene.json",_json(record))
    return {"status":"GENERIC_MULTIPLANE_READY_FOR_ART_REVIEW",
            "revision":revision,"layers":len(world),"outputSHA256":_sha(png),
            "relativeFolder":(SCENES/revision).as_posix(),
            "worldLayers":world,"background":background,
            "noDeploymentNeededForNextPose":True,"artisticApproved":False}


def _receipt(root: Path, revision: str):
    revision = _revision(revision)
    target=root.resolve()/SCENES/revision
    info=json.loads((target/"world-scene.json").read_text("utf8"))
    if info.get("schema")!=VERSION or info.get("revision")!=revision:
        raise ValueError("Generic scene receipt is not valid")
    path=target/"opening.png"
    if path.is_symlink() or _sha(path.read_bytes()) != info["outputSHA256"]:
        raise ValueError("Rendered image was modified since receipt")
    return info,path


def inspect(root: Path, revision: str):
    info,path=_receipt(root,revision)
    with Image.open(path) as image:
        display=image.convert("RGB")
        display.thumbnail((1000,564),Image.Resampling.LANCZOS)
        jpeg=io.BytesIO()
        display.save(jpeg,format="JPEG",quality=59,optimize=True)
    return {"status":"READY","revision":revision,"layers":info["layerCount"],
            "outputSHA256":info["outputSHA256"],
            "relativeFolder":(SCENES/revision).as_posix(),
            "worldLayers":info["layers"],
            "sampleBase64":base64.b64encode(jpeg.getvalue()).decode("ascii"),
            "sampleMimeType":"image/jpeg","artisticApproved":False}


def verify(root: Path, revision: str):
    info,path=_receipt(root,revision)
    rev,image,bg,world=_render_scene(root.resolve(),info["poseSpec"])
    b=io.BytesIO()
    image.save(b,format="PNG",optimize=True)
    if (rev != revision or world != info["layers"] or bg != info["background"]
            or _sha(b.getvalue()) != info["outputSHA256"]):
        raise ValueError("Source-verified scene replay failed")
    return {"status":"GENERIC_MULTIPLANE_REPLAY_VERIFIED",
            "revision":revision,"layers":len(world),
            "outputSHA256":info["outputSHA256"],"worldLayers":world,
            "noDeploymentNeededForNextPose":True,"artisticApproved":False}
