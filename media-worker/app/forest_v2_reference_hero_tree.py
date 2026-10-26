"""Extract the ACTUAL visible giant left tree from the pinned owner reference.

Single source tree, fixed native reference; transparent derived art and no
original overwrite. Never a generic 'olive hero' sprite pretending to match.
This is an image-generation/editing source artifact, not camera work.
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
from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw

from .forest_v2_reference_alignment import (
    REF_PIXEL_SHA, REF_SIZE, file_sha, locate_reference, pixel_sha, _immutable,
)

router=APIRouter()
DEST=Path("images/scene-packs/pastoral-forest/approach-b-v2/reference-faithful-candidates")
ART_NAME="large_left_olive_tree_exact_visible_v1.png"
VIEW_NAME="large_left_olive_tree_source_alignment_v1.png"
META_NAME="large_left_olive_tree_source_alignment_v1.json"
# The actual foreground tree extends off the top/left canvas; source crop
# contains only legitimately visible pixels, not invented hidden backside art.
ROI=(0,0,680,740)
CANOPY_SEEDS=((320,85),(510,160))
TRUNK_SEEDS=((105,410),(115,550))


def _component(mask: np.ndarray, seeds: tuple[tuple[int,int],...], minimum: int) -> np.ndarray:
    n, labels, stats, _=cv2.connectedComponentsWithStats(mask.astype(np.uint8),8)
    selected=[]
    for sx,sy in seeds:
        if sy>=labels.shape[0] or sx>=labels.shape[1]:
            raise ValueError("Source tree seed outside original illustration")
        key=int(labels[sy,sx])
        if key>0 and stats[key,cv2.CC_STAT_AREA]>=minimum:
            selected.append(key)
    if not selected:
        largest=1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA])) if n>1 else 0
        if largest==0 or stats[largest,cv2.CC_STAT_AREA]<minimum:
            raise ValueError("Original tree seed could not isolate a viable silhouette")
        selected=[largest]
    out=np.isin(labels,selected).astype(np.uint8)
    return out


def extract_visible(reference: Image.Image):
    if reference.size!=REF_SIZE or pixel_sha(reference)!=REF_PIXEL_SHA:
        raise ValueError("Not the exact full original forest image")
    arr=np.asarray(reference.convert("RGB"))
    x0,y0,x1,y1=ROI
    view=arr[y0:y1,x0:x1]
    rgb=view.astype(np.int16)
    r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    # Reference palette extraction restricted to original target tree region.
    # Excludes the cyan sky and darker green pine, which have different hues.
    canopy=((r>=125)&(r<=225)&(g>=112)&(g<=208)&(b>=58)&(b<=158)
            &(g-b>=24)&(r-b>=30)&(r>=g-15))
    canopy[410:,:]=False
    canopy=cv2.morphologyEx(canopy.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    canopy=_component(canopy,CANOPY_SEEDS,3500)
    trunk=((r>=90)&(r<=200)&(g>=62)&(g<=150)&(b>=36)&(b<=130)
           &(r-g>=12)&(g-b>=7))
    # Do not accidentally harvest the other golden tree trunk on far right.
    trunk[:,490:]=False
    trunk=cv2.morphologyEx(trunk.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    trunk=_component(trunk,TRUNK_SEEDS,1100)
    merged=np.maximum(canopy,trunk)
    # Include 2px original ink contour without swallowing nearby pine/gold.
    merged=cv2.dilate(merged,np.ones((5,5),np.uint8))
    total=int(np.count_nonzero(merged))
    if total<20000 or total>430000:
        raise ValueError("Large left-tree mask unexpectedly small/bleeding")
    yy,xx=np.nonzero(merged)
    crop=[int(xx.min()+x0),int(yy.min()+y0),
          int(xx.max()+x0+1),int(yy.max()+y0+1)]
    if crop[0]>95 or crop[1]>55 or crop[2]>690 or crop[3]>742:
        raise ValueError("Large left-tree alpha bounds do not match original foreground")
    rgba=np.zeros((REF_SIZE[1],REF_SIZE[0],4),dtype=np.uint8)
    rgba[y0:y1,x0:x1,:3]=view
    rgba[y0:y1,x0:x1,3]=merged*255
    result=Image.fromarray(rgba,"RGBA").crop(tuple(crop))
    if result.getbbox() is None:
        raise ValueError("Source tree alpha empty")
    return result,crop,{"pixelArea":total, "visibleReferenceCrop":crop,
                        "mainCanopyPixels":int(np.count_nonzero(canopy)),
                        "mainTrunkPixels":int(np.count_nonzero(trunk))}


def _png(img:Image.Image)->bytes:
    stream=io.BytesIO()
    img.save(stream,format="PNG",optimize=True)
    return stream.getvalue()


def build(root:Path):
    root=root.resolve()
    _,origin=locate_reference(root)
    if origin is None:
        raise ValueError("Pinned original illustration unavailable on Windows")
    with Image.open(origin) as im:
        source=im.convert("RGBA")
        art,crop,properties=extract_visible(source)
    dest=root/DEST
    original=source.convert("RGB")
    screen=Image.new("RGBA",REF_SIZE,(0,0,0,0))
    screen.alpha_composite(art,tuple(crop[:2]))
    # Visual comparison of ONLY the source extracted artwork against the
    # exact original region (not a claim of hidden pixels).
    left=original.crop((0,0,690,750))
    right=Image.new("RGBA",(690,750),(227,238,240,255))
    right.alpha_composite(screen.crop((0,0,690,750)))
    sheet=Image.new("RGB",(1380,782),"white")
    sheet.paste(left,(0,32))
    sheet.paste(right.convert("RGB"),(690,32))
    draw=ImageDraw.Draw(sheet)
    draw.text((10,8),"ORIGINAL",fill="#1b2630")
    draw.text((700,8),"TRANSPARENT REFERENCE PIXEL CUTOUT",fill="#1b2630")
    art_bytes=_png(art)
    view_bytes=_png(sheet)
    _immutable(dest/ART_NAME,art_bytes)
    _immutable(dest/VIEW_NAME,view_bytes)
    record={
        "schema":"FOREST_V2_ORIGINAL_VISIBLE_HERO_TREE_V1",
        "sourceReferencePixelSHA256":REF_PIXEL_SHA,
        "sourceReferenceFileSHA256":file_sha(origin),
        "cutoutId":"olive_left_frame", "z":3.4,
        "sourceRegionPx":crop,
        "derivedAssetRelative":str(DEST/ART_NAME).replace("\\","/"),
        "imageSHA256":hashlib.sha256(art_bytes).hexdigest(),
        "comparisonSHA256":hashlib.sha256(view_bytes).hexdigest(),
        "extractionStats":properties,
        "stillSourceOnly":True,
        "ownerVisuallyApproved":False,
        "requiresFinalFrameReferenceComparison":True
    }
    _immutable(dest/META_NAME,(json.dumps(record,indent=2,sort_keys=True)+"\n").encode())
    return {"status":"HERO_TREE_REFERENCE_CUTOUT_PENDING_VISUAL_REVIEW",
            "crop":crop,"z":3.4,
            "sourceDerivedCutoutSHA256":record["imageSHA256"],
            "visibleAreaPx":properties["pixelArea"],
            "relativeFolder":str(DEST).replace("\\","/"),
            "artisticApproved":False}


def inspect(root:Path):
    folder=root.resolve()/DEST
    meta=json.loads((folder/META_NAME).read_text("utf8"))
    path=folder/VIEW_NAME
    if file_sha(path)!=meta["comparisonSHA256"] or file_sha(folder/ART_NAME)!=meta["imageSHA256"]:
        raise ValueError("Original source cutout changed")
    with Image.open(path) as image:
        view=image.convert("RGB")
        view.thumbnail((850,490),Image.Resampling.LANCZOS)
        stream=io.BytesIO()
        view.save(stream,format="JPEG",quality=51,optimize=True)
    return {"status":"READY", "sourceReferencePixelSHA256":REF_PIXEL_SHA,
            "cutoutSHA256":meta["imageSHA256"],
            "sourceRegionPx":meta["sourceRegionPx"],
            "sampleMimeType":"image/jpeg","sampleBase64":base64.b64encode(stream.getvalue()).decode("ascii"),
            "artistApproved":False}


@router.post("/api/v1/media/forest-approach-b-v2/frame-zero-extract-original-left-tree")
def extract_route():
    try:return build(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e:raise HTTPException(409,str(e)) from e
    except (ValueError,OSError) as e:raise HTTPException(400,str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/frame-zero-original-left-tree-inspect")
def inspect_route():
    try:return inspect(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except (ValueError,OSError,KeyError) as e:raise HTTPException(400,str(e)) from e
