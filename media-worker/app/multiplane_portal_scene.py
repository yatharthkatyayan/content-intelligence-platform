"""Reusable physically-projected cutout aperture for two depth-layered 2.5D worlds.

The author provides the actual source-local chest/window ellipse on a SHA-pinned
host cutout; the *same projected footprint* excludes all World A rear surfaces.
World B is drawn beneath, so neither source PNG is destructively edited.
This avoids the false static backplate hole that breaks after camera translation.
"""
from __future__ import annotations

import base64
import io
import json
import math
import os
from pathlib import Path
from dataclasses import dataclass

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw

from . import forest_approach_b_camera_v1 as projector
from .multiplane_scene_config import (
    SCENES, _json, _sha, _immutable, _number, _revision, _spec, VERSION,
)

router = APIRouter()
PORTAL_VERSION = "GENERIC_TWO_WORLD_PROJECTED_APERTURE_STATIC_V1"


@dataclass(frozen=True)
class PortalDefinition:
    layer_id: str
    center_x: float
    center_y: float
    radius_x: float
    radius_y: float


def _validated(root: Path, request: dict):
    if not isinstance(request, dict) or set(request) != {"revision", "scene", "destination", "portal"}:
        raise ValueError("Expected revision, SHA-pinned source scene, destination, and portal")
    revision = _revision(request["revision"])
    scene = _spec(root, request["scene"])
    destination = _spec(root, request["destination"])
    if scene[1] != destination[1]:
        raise ValueError("Both worlds must use the same scene canvas")
    raw = request["portal"]
    if not isinstance(raw, dict) or set(raw) != {"hostLayerId", "sourceEllipse"}:
        raise ValueError("Expected hostLayerId and source-local ellipse")
    ellipse = raw["sourceEllipse"]
    if not isinstance(ellipse, dict) or set(ellipse) != {"centerX", "centerY", "radiusX", "radiusY"}:
        raise ValueError("sourceEllipse requires centerX,Y and radiusX,Y")
    id_ = raw["hostLayerId"]
    hosts = [p for p,_,_ in scene[4] if p.id == id_]
    if len(hosts) != 1 or not isinstance(id_, str):
        raise ValueError("Portal host must be one existing original-source cutout")
    host = hosts[0]
    iw, ih = host.rgba.size
    cx = _number(ellipse["centerX"], "centerX", 1, iw-1)
    cy = _number(ellipse["centerY"], "centerY", 1, ih-1)
    rx = _number(ellipse["radiusX"], "radiusX", 3, min(iw,ih)*0.25)
    ry = _number(ellipse["radiusY"], "radiusY", 3, min(iw,ih)*0.25)
    if cx-rx < 1 or cx+rx >= iw or cy-ry < 1 or cy+ry >= ih:
        raise ValueError("Aperture must fit inside physical host cutout")
    if any(p.id == id_ and p.z != host.z for p,_,_ in scene[4]):
        raise ValueError("Duplicate portal host ID")
    if host.z >= max(p.z for p,_,_ in scene[4]):
        raise ValueError("Portal host must have a more distant World A backing plane")
    return revision, scene, destination, PortalDefinition(id_,cx,cy,rx,ry)


def _ellipse_mask(size, ellipse: PortalDefinition) -> Image.Image:
    mask = Image.new("L",size,0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((
        ellipse.center_x-ellipse.radius_x, ellipse.center_y-ellipse.radius_y,
        ellipse.center_x+ellipse.radius_x, ellipse.center_y+ellipse.radius_y
    ), fill=255)
    return mask


def _giant_hole(src: Image.Image, ellipse: PortalDefinition) -> Image.Image:
    """Only compositor-owned RAM alpha; original registered PNG is unchanged."""
    clone = src.copy()
    alpha = clone.getchannel("A")
    mask = _ellipse_mask(src.size, ellipse)
    alpha.paste(0, (0,0), mask)
    clone.putalpha(alpha)
    return clone


def _screen_aperture(host, ellipse: PortalDefinition, cam, size):
    """Project the exact SAME source-image local contour onto far-plane rays."""
    iw,ih = host.rgba.size
    quad=projector._vertical(host)
    left, top = quad[0][0],quad[0][1]
    n = 80
    points = []
    for step in range(n):
        angle=2*math.pi*step/n
        u=ellipse.center_x+math.cos(angle)*ellipse.radius_x
        v=ellipse.center_y+math.sin(angle)*ellipse.radius_y
        vertex=(left+(u/iw)*host.width,
                top-(v/ih)*host.height,
                host.z)
        projected=projector._project(vertex,cam,size)
        if projected is None:
            return None
        points.append(projected)
    mask=Image.new("L",size,0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask


def _draw_props(frame, prepared, cam, size, minimum_z=None, maximum_z=None,
                omit_host=None, host_override=None):
    ordered=sorted(prepared[4], key=lambda x: (-x[0].z,x[2]))
    for prop,_,_ in ordered:
        if minimum_z is not None and prop.z <= minimum_z:
            continue
        if maximum_z is not None and prop.z > maximum_z:
            continue
        image = host_override if prop.id == omit_host else prop.rgba
        projector._composite_quad(frame,image,projector._vertical(prop),cam,size)


def render_portal_frame(prepared_a, prepared_b, ellipse: PortalDefinition,
                        cam=None, output_size=None):
    """Render World B through the giant AND all farther World A layers.

    This static-first API uses the same generic projector; future camera flight
    may call it at sampled global camera poses after validating coverage.
    """
    cam = cam or projector.Camera(0.,0.,0.)
    if prepared_a[1] != prepared_b[1]:
        raise ValueError("Portal worlds must have equal canvas")
    size=tuple(output_size) if output_size is not None else prepared_a[1]
    if len(size)!=2 or any(type(v) is not int or v < 64 or v > 4096 for v in size):
        raise ValueError("Unsupported projected output dimensions")
    host=next(p for p,_,_ in prepared_a[4] if p.id == ellipse.layer_id)
    portal_mask=_screen_aperture(host,ellipse,cam,size)
    if portal_mask is None:
        raise ValueError("Projected host aperture crosses the near plane")

    # World B is a real, independent SHA-backed 2.5D scene rather than a
    # painted portal backdrop. At camera zero its accepted source frame appears
    # through the aperture. We do NOT claim full flight or camera continuity.
    world_b=Image.new("RGBA",size,(0,0,0,0))
    if prepared_b[2].getchannel("A").getextrema()==(255,255):
        world_b.alpha_composite(prepared_b[2].resize(size,Image.Resampling.LANCZOS) if prepared_b[2].size != size else prepared_b[2])
    _draw_props(world_b,prepared_b,projector.Camera(0.,0.,0.),size)

    # The original far background and any ground behind the host are fully
    # opaque where painted; their alpha is cut only along the projected chest.
    world_a_rear=Image.new("RGBA",size,(0,0,0,0))
    if prepared_a[2].getchannel("A").getextrema()==(255,255):
        world_a_rear.alpha_composite(prepared_a[2].resize(size,Image.Resampling.LANCZOS) if prepared_a[2].size != size else prepared_a[2])
    _draw_props(world_a_rear,prepared_a,cam,size,minimum_z=host.z)
    alpha=world_a_rear.getchannel("A")
    alpha.paste(0,(0,0),portal_mask)
    world_a_rear.putalpha(alpha)

    world_b.alpha_composite(world_a_rear)
    _draw_props(world_b,prepared_a,cam,size,maximum_z=host.z,
                omit_host=host.id,host_override=_giant_hole(host.rgba,ellipse))
    return world_b


def render_portal_static(root: Path, request: dict):
    root=root.resolve()
    revision,world_a,world_b,ellipse=_validated(root,request)
    img=render_portal_frame(world_a,world_b,ellipse)
    out=root/SCENES/revision
    buf=io.BytesIO()
    img.save(buf,format="PNG",optimize=True)
    png=buf.getvalue()
    _immutable(out/"opening.png",png)
    record={
        "schema":PORTAL_VERSION, "revision":revision,
        "cameraXYZ":[0.,0.,0.],
        "cameraRotationDegrees":[0.,0.,0.],
        "portal":{"hostLayerId":ellipse.layer_id,"sourceEllipse":{
            "centerX":ellipse.center_x,"centerY":ellipse.center_y,
            "radiusX":ellipse.radius_x,"radiusY":ellipse.radius_y}},
        "visualContract":"PROJECTED_SAME_SCREEN_CONTOUR_EXCLUDES_BOTH_HOST_AND_REAR_WORLD",
        "originalSourceArtUnmodified":True,
        "notYetCameraFlightValidated":True,
        "poseSpec":request,"outputSHA256":_sha(png),
        "worldALayers":len(world_a[4]),"worldBLayers":len(world_b[4]),
        "artisticApproved":False
    }
    _immutable(out/"portal-scene.json",_json(record))
    return {"status":"WINDOWS_PROJECTED_TWO_WORLD_PORTAL_STATIC_READY_FOR_REVIEW",
            "revision":revision, "outputSHA256":record["outputSHA256"],
            "relativeFolder":SCENES.joinpath(revision).as_posix(),
            "worldALayers":record["worldALayers"],"worldBLayers":record["worldBLayers"],
            "originalSourceArtUnmodified":True,"artisticApproved":False}


def _receipt(root: Path, revision):
    out=root.resolve()/SCENES/_revision(revision)
    p=out/"portal-scene.json"
    if out.is_symlink() or p.is_symlink():
        raise ValueError("Unsafe portal receipt")
    record=json.loads(p.read_text("utf8"))
    if record.get("schema")!=PORTAL_VERSION or record.get("revision")!=revision:
        raise ValueError("Wrong portal receipt")
    return out,record


def inspect_portal_static(root: Path, revision):
    out,record=_receipt(root,revision)
    raw=(out/"opening.png").read_bytes()
    if _sha(raw)!=record["outputSHA256"]:
        raise ValueError("Portal composite PNG was modified")
    with Image.open(io.BytesIO(raw)) as src:
        preview=src.convert("RGB")
        preview.thumbnail((1000,564),Image.Resampling.LANCZOS)
        sample=io.BytesIO()
        preview.save(sample,format="JPEG",quality=62,optimize=True)
    return {"status":"READY","revision":revision,"outputSHA256":record["outputSHA256"],
            "sampleBase64":base64.b64encode(sample.getvalue()).decode("ascii"),
            "sampleMimeType":"image/jpeg","artisticApproved":False}


def verify_portal_static(root: Path, revision):
    out,record=_receipt(root,revision)
    source=record["poseSpec"]
    _,world_a,world_b,aperture=_validated(root.resolve(),source)
    original=render_portal_frame(world_a,world_b,aperture)
    buf=io.BytesIO()
    original.save(buf,format="PNG",optimize=True)
    actual=_sha(buf.getvalue())
    if actual!=record["outputSHA256"] or actual!=_sha((out/"opening.png").read_bytes()):
        raise ValueError("Source-pinned projected portal replay SHA mismatch")
    return {"status":"WINDOWS_PROJECTED_TWO_WORLD_PORTAL_STATIC_VERIFIED",
            "revision":revision,"outputSHA256":actual,
            "sourceArtUnmodified":True,"worldALayers":record["worldALayers"],
            "worldBLayers":record["worldBLayers"],"cameraFlightValidated":False,
            "artisticApproved":False}


def _media_root():
    return Path(os.getenv("MEDIA_ROOT", "/app/generated"))


@router.post("/api/v1/media/multiplane-portal-scene/render")
def portal_render(payload: dict):
    try:
        return render_portal_static(_media_root(),payload)
    except FileExistsError as error:
        raise HTTPException(status_code=409,detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422,detail=str(error)) from error


@router.get("/api/v1/media/multiplane-portal-scene/inspect/{revision}")
def portal_inspect(revision: str):
    try:
        return inspect_portal_static(_media_root(),revision)
    except (ValueError,FileNotFoundError) as error:
        raise HTTPException(status_code=422,detail=str(error)) from error


@router.get("/api/v1/media/multiplane-portal-scene/verify/{revision}")
def portal_verify(revision: str):
    try:
        return verify_portal_static(_media_root(),revision)
    except (ValueError,FileNotFoundError) as error:
        raise HTTPException(status_code=422,detail=str(error)) from error
