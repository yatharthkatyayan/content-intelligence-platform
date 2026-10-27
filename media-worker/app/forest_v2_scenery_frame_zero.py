"""Five source-registered Forest V2 scenery cards at CAMERA ZERO ONLY.

No boy, trees, rocks, camera travel, video or RGB-error optimization.
Use the owner's SHA-pinned original illustrated pixels wherever scenery is
visible; fill pixels occluded by foreground props with the existing derived
scenic source art. All five quads face the camera in XY (including meadow).
This is a scenery-only artistic CANDIDATE for owner's visual review.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from fastapi import APIRouter, HTTPException

from . import forest_approach_b_camera_v1 as v1
from .forest_v2_reference_alignment import (
    REF_SIZE, REF_PIXEL_SHA, file_sha, locate_reference, pixel_sha, _immutable,
)
from .forest_v2_scene_preview import load_scene
from .forest_v2_frame_zero_lock import _plane, _ground_underlay, _shift_at_camera_zero

router = APIRouter()
REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/scenery-only-reference-v1")
VERSION = "FOREST_V2_REFERENCE_VISIBLE_SCENERY_FIVE_XY_CARDS_V1"
STAGES = (
    ("sky", 1000.0, 0, 350),
    ("mountains", 38.0, 350, 535),
    ("treeline", 17.0, 535, 635),
    ("ground-underlay", 14.0, 635, REF_SIZE[1]),
    ("meadow-path", 13.99, 635, REF_SIZE[1]),
)
# Broad CONSERVATIVE foreground-exclusion polygons in actual reference pixels.
# They purposely include some background around figures: don't accidentally
# promote tree/boy/rock pixels into the authoritative scenery cutouts.
# Their interiors are painted by the existing scenic plates, not the subject.
FRONT_EXCLUSION_POLYGONS = (
    ((0,0),(600,0),(615,135),(425,190),(370,330),(320,545),
     (465,665),(465,940),(0,940)),
    ((315,180),(370,245),(445,505),(450,682),(198,682),
     (210,496),(254,280)),
    ((435,357),(557,352),(585,656),(395,684)),
    ((567,250),(735,250),(811,323),(812,553),(850,859),
     (460,858),(500,570),(537,363)),
    ((1245,248),(1478,255),(1520,703),(1214,695)),
    ((1470,5),(1671,0),(1671,785),(1375,744),(1402,365)),
    ((0,616),(580,607),(630,940),(0,940)),
    ((1115,540),(1671,500),(1671,940),(1080,940)),
)


def _png(image: Image.Image) -> bytes:
    stream=io.BytesIO()
    image.save(stream,format="PNG",optimize=True)
    return stream.getvalue()


def _foreground_mask() -> np.ndarray:
    mask=np.zeros((REF_SIZE[1],REF_SIZE[0]),dtype=np.uint8)
    for vertices in FRONT_EXCLUSION_POLYGONS:
        cv2.fillPoly(mask,[np.array(vertices,dtype=np.int32)],255)
    return cv2.dilate(mask,np.ones((21,21),np.uint8),iterations=1)


def _reference_overlay(reference: Image.Image, lo: int, hi: int, excluded: np.ndarray):
    """Source pixels only in the identified exposed-scenery band."""
    pixels=np.asarray(reference.convert("RGB"))
    strength=(255-excluded).copy()
    strength[:lo,:]=0
    strength[hi:,:]=0
    # Feather edges of excluded subjects without inventing replacement colors.
    strength=cv2.GaussianBlur(strength,(11,11),2.0)
    output=np.dstack((pixels,strength)).astype(np.uint8)
    return Image.fromarray(output,"RGBA"),int(np.count_nonzero(strength>240))


def _projected(prop:v1.Prop)->Image.Image:
    out=Image.new("RGBA",REF_SIZE,(0,0,0,0))
    v1._composite_quad(out,prop.rgba,v1._vertical(prop),
                       v1.Camera(0.0,0.0,0.0),REF_SIZE)
    return out


def _scenic_bases(root:Path):
    scene=load_scene(root)
    return (
        scene.world.sky.convert("RGBA"),
        _projected(_shift_at_camera_zero(scene.far,-85.0,15.0)),
        _projected(scene.mid),
        _ground_underlay(scene.terrain),
        scene.meadow.convert("RGBA"),
    )


def _build_images(root: Path):
    root=root.resolve()
    _,reference_path=locate_reference(root)
    if reference_path is None or reference_path.is_symlink():
        raise ValueError("Pinned original reference unavailable on Windows media root")
    with Image.open(reference_path) as im:
        if im.size != REF_SIZE or pixel_sha(im) != REF_PIXEL_SHA:
            raise ValueError("Wrong source illustration; refuse scenery construction")
        reference=im.convert("RGB")
    bases=_scenic_bases(root)
    foreground=_foreground_mask()
    layers=[]
    painting=Image.new("RGBA",REF_SIZE,(0,0,0,0))
    for (name,z,lo,hi),base in zip(STAGES,bases):
        if base.size!=REF_SIZE:
            raise ValueError("Scenic source has unexpected canvas")
        # Sky and all other bases are the actual source art, not synthetic
        # substitute colors. This does not modify their source files.
        original_visible,count=_reference_overlay(reference,lo,hi,foreground)
        card=Image.alpha_composite(base,original_visible)
        plane=_plane(name,card,z)
        if plane.z!=z or plane.x!=0 or plane.y!=0:
            raise ValueError("Every scenery cutout must be an upright XY plane")
        painting.alpha_composite(card)
        layers.append((name,plane,card,count))
    if painting.getextrema()[3][0] < 255:
        # Preserve identical owner source sky as fallback, never opaque black.
        sky=bases[0].copy()
        sky.alpha_composite(painting)
        painting=sky
    return reference,painting.convert("RGB"),layers,foreground,reference_path


def _comparison(reference:Image.Image, candidate:Image.Image)->Image.Image:
    width,height=REF_SIZE
    out=Image.new("RGB",(width*2,height+50),(241,244,246))
    out.paste(reference,(0,50))
    out.paste(candidate,(width,50))
    d=ImageDraw.Draw(out)
    d.text((18,16),"ORIGINAL FOREST ILLUSTRATION",fill=(15,24,33))
    d.text((width+18,16),"SCENERY ONLY — FIVE XY CARDS, NO FOREGROUND",fill=(15,24,33))
    return out


def render(root:Path)->dict:
    root=root.resolve()
    reference,final,layers,mask,source=_build_images(root)
    base=root/REL
    staged={}
    records=[]
    cumulative=Image.new("RGBA",REF_SIZE,(0,0,0,0))
    for i,(name,prop,card,visible_count) in enumerate(layers):
        asset_name=f"{i:02d}-{name}-xy-cutout.png"
        staged[asset_name]=_png(card)
        cumulative.alpha_composite(card)
        cumulative_name=f"{i:02d}-{name}-cumulative.png"
        staged[cumulative_name]=_png(cumulative)
        records.append({
            "layer":i,"name":name,"assetPNG":asset_name,
            "cumulativePNG":cumulative_name,
            "assetSHA256":hashlib.sha256(staged[asset_name]).hexdigest(),
            "cumulativeSHA256":hashlib.sha256(staged[cumulative_name]).hexdigest(),
            "z":prop.z, "worldX":prop.x, "worldY":prop.y,
            "physicalWidth":prop.width, "physicalHeight":prop.height,
            "orientation":"WORLD_XY_CAMERA_FACING",
            "exactReferenceExposedPixelCount":visible_count,
        })
    staged["scenery-only-opening.png"]=_png(final)
    staged["scenery-vs-original.png"]=_png(_comparison(reference,final))
    mask_preview=Image.fromarray(255-mask,"L")
    staged["reference-scenery-source-visible-mask.png"]=_png(mask_preview)
    for name,data in staged.items():
        _immutable(base/name,data)
    report={
        "schema":VERSION,
        "status":"SCENERY_ONLY_PREVIEW_READY_AWAITING_VISUAL_REVIEW",
        "referencePixelSHA256":REF_PIXEL_SHA,
        "referenceFileSHA256":file_sha(source),
        "referenceSize":list(REF_SIZE),
        "cameraXYZ":[0,0,0],"cameraYawPitchRoll":[0,0,0],
        "groundOnXYPlane":True,
        "noForegroundProps":True,"noCameraMotion":True,"videoRendered":False,
        "artisticApproved":False,
        "sourcePolicy":"COPY_EXPOSED_REFERENCE_SCENERY_PIXELS_OVER_EXISTING_SCENIC_ART; EXCLUDE_FOREGROUND_POLYGONS",
        "originalOccludedPixelsNotInvented":True,
        "layers":records,
        "outputs":{k:hashlib.sha256(v).hexdigest() for k,v in staged.items()},
        "relativeFolder":str(REL).replace("\\","/"),
    }
    data=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode("utf8")
    _immutable(base/"scenery-only-manifest.json",data)
    return {"status":report["status"],"layers":len(records),
            "groundOnXYPlane":True,"openingSHA256":report["outputs"]["scenery-only-opening.png"],
            "comparisonSHA256":report["outputs"]["scenery-vs-original.png"],
            "manifestSHA256":hashlib.sha256(data).hexdigest(),
            "relativeFolder":report["relativeFolder"],
            "artisticApproved":False,"videoRendered":False}


def inspect(root:Path,view:str)->dict:
    if view not in ("opening","comparison","source-mask"):
        raise ValueError("Unknown scene image")
    folder=root.resolve()/REL
    report=json.loads((folder/"scenery-only-manifest.json").read_text("utf8"))
    names={"opening":"scenery-only-opening.png",
           "comparison":"scenery-vs-original.png",
           "source-mask":"reference-scenery-source-visible-mask.png"}
    name=names[view]
    path=folder/name
    if path.is_symlink() or file_sha(path)!=report["outputs"][name]:
        raise ValueError("Scenery preview changed since original-source comparison")
    with Image.open(path) as source:
        image=source.convert("RGB")
        # Detailed side-by-side retained full native width on disk.
        image.thumbnail((1200,480) if view=="comparison" else (950,535),
                        Image.Resampling.LANCZOS)
        buf=io.BytesIO()
        image.save(buf,"JPEG",quality=67,optimize=True)
    return {"status":"READY","view":view,
            "sourcePNGVerified":True,
            "fullResolutionSHA256":report["outputs"][name],
            "relativeFolder":report["relativeFolder"],
            "sampleBase64":base64.b64encode(buf.getvalue()).decode("ascii"),
            "sampleMimeType":"image/jpeg","artistApproved":False}


def verify(root:Path)->dict:
    root=root.resolve()
    report=json.loads((root/REL/"scenery-only-manifest.json").read_text("utf8"))
    if report.get("schema")!=VERSION or report.get("referencePixelSHA256")!=REF_PIXEL_SHA:
        raise ValueError("Incorrect original source")
    if report.get("noForegroundProps") is not True or report.get("groundOnXYPlane") is not True:
        raise ValueError("Not a scenery-only XY image")
    for name,expected in report["outputs"].items():
        if file_sha(root/REL/name)!=expected:
            raise ValueError("Scenery saved image changed: "+name)
    source,final,_,_,_= _build_images(root)
    if hashlib.sha256(_png(final)).hexdigest()!=report["outputs"]["scenery-only-opening.png"]:
        raise ValueError("Scenery image does not replay from original sources")
    return {"status":"SCENERY_ONLY_REPLAY_VERIFIED","layers":len(report["layers"]),
            "groundOnXYPlane":True,"artisticApproved":False,"videoRendered":False}


@router.post("/api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-render")
def render_route():
    try:return render(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e:raise HTTPException(status_code=409,detail=str(e)) from e
    except (ValueError,OSError,KeyError) as e:raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-inspect/{view}")
def inspect_route(view:str):
    try:return inspect(Path(os.getenv("MEDIA_ROOT","/app/generated")),view)
    except (ValueError,OSError,KeyError) as e:raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-verify")
def verify_route():
    try:return verify(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except (ValueError,OSError,KeyError) as e:raise HTTPException(status_code=400,detail=str(e)) from e
