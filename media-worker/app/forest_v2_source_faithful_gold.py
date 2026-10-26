"""Experimental reference-faithful gold tree cutouts, no original overwrite.

The original illustration contains two NARROW gold trees, not the broad olive
tree asset accidentally reused for both mid placements. Extract visible pixels
with exact source RGB, pinned coordinates and edge-constrained components.
Source occlusions remain missing until approved whole-asset reconstruction.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
from dataclasses import replace

import numpy as np
from PIL import Image
from fastapi import APIRouter, HTTPException

from . import forest_approach_b_camera_v1 as v1
from . import forest_v2_scene_preview as v2
from .forest_v2_reference_alignment import REF_SIZE, REF_PIXEL_SHA, OUTPUT_RELATIVE, locate_reference, pixel_sha, file_sha, _immutable

router=APIRouter()
ASSET_FOLDER=Path("images/scene-packs/pastoral-forest/approach-b-v2/reference-faithful-candidates")
CONFIGS=(
 {"id":"olive_left_mid","filename":"gold_tree_left_ref_cutout_v1.png","z":11.0,
  "canopySeed":[474,450],"canopyROI":[405,370,562,676],
  "trunkSeed":[477,580],"trunkROI":[440,502,528,678],
  "expectedBBox":[420,396,544,665]},
 {"id":"olive_right_mid","filename":"gold_tree_right_ref_cutout_v1.png","z":10.5,
  "canopySeed":[1356,345],"canopyROI":[1200,245,1485,720],
  "trunkSeed":[1387,570],"trunkROI":[1310,397,1454,700],
  "expectedBBox":[1278,274,1495,678]}
)


def _component_by_edges(rgb: np.ndarray, roi: list[int], seed: list[int]) -> np.ndarray:
    """Isolate the region INSIDE the exact dark cartoon canopy silhouette."""
    import cv2
    x0,y0,x1,y1=roi
    local=rgb[y0:y1,x0:x1]
    gray=cv2.cvtColor(local,cv2.COLOR_RGB2GRAY)
    edges=cv2.Canny(gray,20,72)
    edges=cv2.morphologyEx(edges,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    edges=cv2.dilate(edges,np.ones((3,3),np.uint8))
    _,labels=cv2.connectedComponents((edges==0).astype(np.uint8),connectivity=8)
    label=int(labels[seed[1]-y0,seed[0]-x0])
    if label<=0:
        raise ValueError("Golden canopy seed landed on ink outline")
    mask=(labels==label).astype(np.uint8)
    if not 5000 <= int(mask.sum()) <= 65000:
        raise ValueError("Gold canopy unexpectedly empty/bleeding")
    return _paste_component(rgb.shape[:2],roi,mask)


def _component_by_brown(rgb: np.ndarray, roi: list[int], seed: list[int]) -> np.ndarray:
    """Exact reference branch/trunk ink and brown fill; restricted component."""
    import cv2
    x0,y0,x1,y1=roi
    a=rgb[y0:y1,x0:x1].astype(np.int16)
    r,g,b=a.transpose(2,0,1)
    brown=((r>125)&(r<195)&(g>80)&(g<156)&(b>47)&(b<119)
           &((r-g)>14)&((g-b)>12)).astype(np.uint8)
    brown=cv2.morphologyEx(brown,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    _,labels=cv2.connectedComponents(brown,connectivity=8)
    label=int(labels[seed[1]-y0,seed[0]-x0])
    if label<=0:
        raise ValueError("Golden trunk pixel was not brown")
    mask=(labels==label).astype(np.uint8)
    if not 500 <= int(mask.sum()) <= 9000:
        raise ValueError("Golden trunk segmentation outside expected area")
    return _paste_component(rgb.shape[:2],roi,mask)


def _paste_component(shape: tuple[int,int],roi: list[int],component: np.ndarray) -> np.ndarray:
    result=np.zeros(shape,dtype=np.uint8)
    x0,y0,x1,y1=roi
    result[y0:y1,x0:x1]=component
    return result


def exact_visible_sprite(reference: Image.Image, config: dict) -> tuple[Image.Image, list[int]]:
    import cv2
    if reference.size!=REF_SIZE or pixel_sha(reference)!=REF_PIXEL_SHA:
        raise ValueError("Original full reference pixel fingerprint changed")
    rgb=np.asarray(reference.convert("RGB"))
    canopy=_component_by_edges(rgb,config["canopyROI"],config["canopySeed"])
    trunk=_component_by_brown(rgb,config["trunkROI"],config["trunkSeed"])
    # Restore 2px ink stroke around the original isolated fill and branch.
    joined=cv2.dilate(np.maximum(canopy,trunk),np.ones((5,5),np.uint8))
    bbox=cv2.boundingRect(joined)
    x,y,w,h=[int(v) for v in bbox]
    guard=config["expectedBBox"]
    if not (guard[0]<=x and guard[1]<=y and x+w<=guard[2] and y+h<=guard[3]):
        raise ValueError("Golden visible pixels exceed approved original tree bounds")
    rgba=np.dstack((rgb,np.clip(joined*255,0,255).astype(np.uint8)))
    image=Image.fromarray(rgba,"RGBA").crop((x,y,x+w,y+h))
    if image.getbbox() is None:
        raise ValueError("Empty source-faithful visible tree")
    return image,[x,y,x+w,y+h]


def _world_from_source_box(id: str, z: float, crop: list[int], art: Image.Image) -> v1.Prop:
    x0,y0,x1,y1=crop
    focal=v1.FOCAL_REF
    px=(x0+x1)/2.0
    py=(y0+y1)/2.0
    return v1.Prop(id,id,z, (px-REF_SIZE[0]/2)*z/focal,
                   -(py-REF_SIZE[1]/2)*z/focal,
                   (x1-x0)*z/focal,(y1-y0)*z/focal,art)


def run(root: Path) -> dict:
    root=root.resolve()
    status,source_path=locate_reference(root)
    if source_path is None:
        raise ValueError("Reference pixels unavailable on owner Windows mount")
    parent=root/OUTPUT_RELATIVE/("ref-"+REF_PIXEL_SHA[:16])
    frozen=json.loads((parent/"replayable-world-depth-snapshot.json").read_text("utf8"))
    fit=json.loads((parent/"reference-geometric-fit-candidate-v1.json").read_text("utf8"))
    if fit["parentManifestSHA256"]!=file_sha(parent/"replayable-world-depth-snapshot.json"):
        raise ValueError("Changed parent XYZ scene; preserve actual measured revision")
    scene=v2.load_scene(root)
    if scene.world.world_fingerprint!=frozen["sceneWorldFingerprint"]:
        raise ValueError("Scene source changed")
    folder=root/ASSET_FOLDER
    extracted={}
    with Image.open(source_path) as img:
        for config in CONFIGS:
            new_art, crop=exact_visible_sprite(img,config)
            stream=io.BytesIO()
            new_art.save(stream,format="PNG",optimize=True)
            raw=stream.getvalue()
            dest=folder/config["filename"]
            _immutable(dest,raw)
            prop=_world_from_source_box(config["id"],config["z"],crop,new_art)
            extracted[config["id"]]={"crop":crop,"prop":prop,"sha256":hashlib.sha256(raw).hexdigest(),
                     "relativePath":str((ASSET_FOLDER/config["filename"])).replace("\\","/")}
    props=[]
    for old in scene.objects:
        if old.id in extracted:
            props.append(extracted[old.id]["prop"])
        elif old.id in fit["objects"]:
            t=fit["objects"][old.id]
            if (t["z"]!=old.z or t["width"]!=old.width or t["height"]!=old.height):
                raise ValueError("Non-preserved source depth or dimensions")
            props.append(v1.Prop(old.id,old.asset,old.z,t["x"],t["y"],old.width,old.height,old.rgba))
        else:
            props.append(old)
    candidate=replace(scene,objects=tuple(props))
    with Image.open(source_path) as img:
        reference=img.convert("RGB")
    first=v2.frame(scene,0.0,REF_SIZE)
    fixed=v2.frame(candidate,0.0,REF_SIZE)
    ref_array=np.asarray(reference,dtype=np.int16)
    before=float(np.abs(np.asarray(first,dtype=np.int16)-ref_array).mean())
    after=float(np.abs(np.asarray(fixed,dtype=np.int16)-ref_array).mean())
    visuals={"gold-reference-candidate.png":fixed,
             "gold-reference-half-blend.png":Image.blend(reference,fixed,0.5)}
    image_shas={}
    for name,image in visuals.items():
        stream=io.BytesIO()
        image.save(stream,format="PNG",optimize=True)
        data=stream.getvalue()
        _immutable(folder/name,data)
        image_shas[name]=hashlib.sha256(data).hexdigest()
    allprops=(candidate.far,candidate.mid,*candidate.objects)
    manifest={
        "schema":"FOREST_V2_SOURCE_FAITHFUL_GOLD_TREES_CANDIDATE_V1",
        "status":"CANDIDATE_SOURCE_PIXELS_NOT_YET_APPROVED",
        "referencePixelSHA256":REF_PIXEL_SHA,
        "referenceFileSHA256":file_sha(source_path),
        "parentDepthManifestSHA256":file_sha(parent/"replayable-world-depth-snapshot.json"),
        "parentFitManifestSHA256":file_sha(parent/"reference-geometric-fit-candidate-v1.json"),
        "camera":frozen["camera"],
        "objects":{p.id:{"x":p.x,"y":p.y,"z":p.z,
                          "width":p.width,"height":p.height,
                          "sourceAsset":p.asset} for p in allprops},
        "referenceDerivedCutouts":[{"id":key,"sourceBox":data["crop"],
            "fileSHA256":data["sha256"],"relativePath":data["relativePath"]}
            for key,data in extracted.items()],
        "beforeRGBMAE":round(before,3),"candidateRGBMAE":round(after,3),
        "candidateOpeningPNGHashes":image_shas,
        "sourceBacksideArtCompleted":False,
        "sourceVisibleContourPixelsCopied":True,
        "original9PNGsAnd7SVGsUnmodified":True,
        "silhouetteApproved":False,"usableForFinalVideo":False,
    }
    doc=(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode()
    _immutable(folder/"gold-reference-candidate-depth-world-v1.json",doc)
    return {"status":manifest["status"],"assets":manifest["referenceDerivedCutouts"],
            "allWorldDepthsSaved":len(allprops),
            "beforeMAE":manifest["beforeRGBMAE"],"candidateMAE":manifest["candidateRGBMAE"],
            "relativeFolder":str(ASSET_FOLDER).replace("\\","/"),
            "manifestSHA256":hashlib.sha256(doc).hexdigest(),
            "silhouetteApproved":False,"videoRendered":False}


def replay_saved_world(root: Path) -> dict:
    """Rebuild exact gold-candidate view from frozen source hashes and XYZ sizes."""
    root=root.resolve()
    folder=root/ASSET_FOLDER
    manifest_path=folder/"gold-reference-candidate-depth-world-v1.json"
    manifest=json.loads(manifest_path.read_text("utf8"))
    if (manifest["schema"]!="FOREST_V2_SOURCE_FAITHFUL_GOLD_TREES_CANDIDATE_V1"
            or manifest["referencePixelSHA256"]!=REF_PIXEL_SHA
            or manifest["silhouetteApproved"] or manifest["usableForFinalVideo"]):
        raise ValueError("Unrecognized or incorrectly promoted gold world snapshot")
    parent=root/OUTPUT_RELATIVE/("ref-"+REF_PIXEL_SHA[:16])
    if file_sha(parent/"replayable-world-depth-snapshot.json")!=manifest["parentDepthManifestSHA256"]:
        raise ValueError("Original world snapshot changed")
    if file_sha(parent/"reference-geometric-fit-candidate-v1.json")!=manifest["parentFitManifestSHA256"]:
        raise ValueError("Parent geometric fit changed")
    scene=v2.load_scene(root)
    frozen=json.loads((parent/"replayable-world-depth-snapshot.json").read_text("utf8"))
    if scene.world.world_fingerprint!=frozen["sceneWorldFingerprint"]:
        raise ValueError("Source world fingerprint changed")
    golds={x["id"]:x for x in manifest["referenceDerivedCutouts"]}
    if set(golds)!={"olive_left_mid","olive_right_mid"}:
        raise ValueError("Missing source-exact golden tree candidate")
    records=manifest["objects"]
    if len(records)!=10:
        raise ValueError("Wrong number of world instances in saved scene")
    props=[]
    for source_prop in scene.objects:
        saved=records[source_prop.id]
        if source_prop.id in golds:
            asset=folder/Path(golds[source_prop.id]["relativePath"]).name
            if not asset.is_file() or file_sha(asset)!=golds[source_prop.id]["fileSHA256"]:
                raise ValueError("Source-exact original tree asset changed")
            with Image.open(asset) as im:
                rgba=im.convert("RGBA")
        else:
            rgba=source_prop.rgba
            if saved["sourceAsset"]!=source_prop.asset:
                raise ValueError("Non-gold object asset changed")
        props.append(v1.Prop(source_prop.id,saved["sourceAsset"],float(saved["z"]),
                             float(saved["x"]),float(saved["y"]),
                             float(saved["width"]),float(saved["height"]),rgba))
    for special in (scene.far,scene.mid):
        saved=records[special.id]
        if any(saved[k]!=getattr(special,k) for k in ("x","y","z","width","height")):
            raise ValueError("Complete scenic plate world position changed")
    candidate=replace(scene,objects=tuple(props))
    rendered=v2.frame(candidate,0,REF_SIZE)
    png=io.BytesIO()
    rendered.save(png,format="PNG",optimize=True)
    expected=manifest["candidateOpeningPNGHashes"]["gold-reference-candidate.png"]
    actual=hashlib.sha256(png.getvalue()).hexdigest()
    if actual!=expected:
        raise ValueError("Candidate cannot be reproduced bit-for-bit from persisted world poses")
    return {"status":"REPLAY_VERIFIED_CANDIDATE","sourceReferencePixelSHA256":REF_PIXEL_SHA,
            "objectsVerified":len(records),"originalAssetCountUnaffected":9,
            "candidateManifestSHA256":file_sha(manifest_path),
            "openingPNG_SHA256":actual,
            "sourceCutoutsVerified":len(golds),
            "silhouetteApproved":False,"videoRendered":False}


@router.get("/api/v1/media/forest-approach-b-v2/gold-reference-replay-verify")
def replay_route():
    try:
        return replay_saved_world(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except (OSError,ValueError,KeyError,FileNotFoundError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e


@router.post("/api/v1/media/forest-approach-b-v2/gold-reference-candidate")
def run_route():
    try:
        return run(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409,detail=str(e)) from e
    except (ValueError,OSError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/gold-reference-inspect/{label}")
def inspect_route(label: str):
    try:
        if label not in ("candidate","half-blend"):
            raise ValueError("Invalid fixed golden-tree preview")
        folder=Path(os.getenv("MEDIA_ROOT","/app/generated")).resolve()/ASSET_FOLDER
        report=json.loads((folder/"gold-reference-candidate-depth-world-v1.json").read_text("utf8"))
        name="gold-reference-"+label+".png"
        raw=(folder/name).read_bytes()
        sha=hashlib.sha256(raw).hexdigest()
        if sha!=report["candidateOpeningPNGHashes"][name]:
            raise ValueError("Golden-tree preview checksum changed")
        from PIL import Image
        import base64
        with Image.open(io.BytesIO(raw)) as im:
            image=im.convert("RGB")
            image.thumbnail((580,327),Image.Resampling.LANCZOS)
            out=io.BytesIO()
            image.save(out,format="JPEG",quality=52,optimize=True)
        return {"status":"READY","label":label,"originalArtisticApproval":False,
                "sha256":sha,"sampleBase64":base64.b64encode(out.getvalue()).decode("ascii"),
                "sampleMimeType":"image/jpeg"}
    except (ValueError,OSError,KeyError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e
