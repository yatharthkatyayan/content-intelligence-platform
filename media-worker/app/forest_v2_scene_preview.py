"""Owner-Windows V2 scene-completeness multiview stills from existing fixed cutouts.

Not a new camera choreography or video render. Reuses V1 world and its camera
poses for a controlled before/after comparison while replacing only backplates
and adding an opaque illustrated horizontal underlay beneath original meadow.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
from dataclasses import dataclass
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image

from . import forest_approach_b_camera_v1 as v1
from .forest_v2_scene_builder import prepare, OLD_REL, OUTPUT_REL, SCENIC_PAIRS, GROUND_NAME
from .forest_v2_scenic_assets import verified_installed, RELATIVE as INPUT_REL

router = APIRouter()
STILL_REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/preview")
TIMES = (0.0, 2.0, 4.0, 5.75)
WIDTH, HEIGHT = 1280, 720
LABELS = ("opening", "near", "middle", "late")


@dataclass
class Scene:
    world: v1.World
    far: v1.Prop
    mid: v1.Prop
    objects: tuple[v1.Prop, ...]
    terrain: Image.Image
    meadow: Image.Image


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load_scene(root: Path) -> Scene:
    root = root.resolve()
    old = v1.load_world(root)
    if verified_installed(root)["status"] != "READY":
        raise ValueError("V2 generated artwork is not installed")
    derived = root / OUTPUT_REL
    pairs = dict(SCENIC_PAIRS)
    new_props = {}
    for p in old.props:
        original_name = p.asset + ".png"
        if original_name not in pairs:
            continue
        src = root / OLD_REL / original_name
        dest = derived / pairs[original_name]
        with Image.open(src) as image:
            bbox = v1._bbox_alpha(image.convert("RGBA"))
        with Image.open(dest) as image:
            out = image.convert("RGBA")
            newbox = v1._bbox_alpha(out)
        unit_x = p.width / (bbox[2]-bbox[0])
        unit_y = p.height / (bbox[3]-bbox[1])
        middle_orig_x = (bbox[0] + bbox[2])/2
        middle_orig_y = (bbox[1] + bbox[3])/2
        middle_new_x = (newbox[0] + newbox[2])/2
        middle_new_y = (newbox[1] + newbox[3])/2
        # CRITICAL: compensate new bottom extension so original approved
        # skyline and original top/tree silhouette are not reprojected.
        new_props[p.id] = v1.Prop(p.id, p.asset, p.z,
            p.x + (middle_new_x-middle_orig_x)*unit_x,
            p.y - (middle_new_y-middle_orig_y)*unit_y,
            (newbox[2]-newbox[0])*unit_x,
            (newbox[3]-newbox[1])*unit_y, out.crop(newbox))
    with Image.open(root / INPUT_REL / GROUND_NAME) as im:
        terrain = im.convert("RGBA")
    far = new_props["mountain_group"]
    mid = new_props["mid_forest_group"]
    objects = tuple(p for p in old.props if p.id not in new_props)
    return Scene(old,far,mid,objects,terrain,old.ground)


def frame(scene: Scene, t: float, size=(WIDTH,HEIGHT)) -> Image.Image:
    cam = v1.camera_at(t)
    canvas = Image.new("RGBA",size,(0,0,0,0))
    v1._composite_quad(canvas,scene.world.sky,v1._sky_quad(),cam,size)
    for p in (scene.far,scene.mid):
        v1._composite_quad(canvas,p.rgba,v1._vertical(p),cam,size)
    plane, under = v1._floor_quad(scene.terrain)
    v1._composite_quad(canvas,under,plane,cam,size)
    overlay_plane, overlay = v1._floor_quad(scene.meadow)
    v1._composite_quad(canvas,overlay,overlay_plane,cam,size)
    for p in scene.objects:
        v1._composite_quad(canvas,p.rgba,v1._vertical(p),cam,size)
    sky = scene.world.sky.resize(size,Image.Resampling.BILINEAR)
    sky.alpha_composite(canvas)
    return sky.convert("RGB")


def render(root: Path) -> dict:
    root = root.resolve()
    stage = prepare(root)
    scene = load_scene(root)
    base = root / STILL_REL
    base.mkdir(parents=True,exist_ok=True)
    records=[]
    for t,label in zip(TIMES,LABELS):
        image=frame(scene,t)
        out=io.BytesIO()
        image.save(out,format="PNG",optimize=True)
        raw=out.getvalue()
        target=base/("forest-scenic-v2-"+label+".png")
        if target.exists() or target.is_symlink():
            if target.is_symlink() or _sha(target.read_bytes()) != _sha(raw):
                raise FileExistsError("Refusing to overwrite former V2 preview: "+target.name)
        else:
            with target.open("xb") as f: f.write(raw)
        records.append({"label":label,"time":t,"filename":target.name,
                        "sha256":_sha(raw),"width":WIDTH,"height":HEIGHT})
    result={"schema":"FOREST_SCENIC_V2_MULTIVIEW_STATIC_QA_V1",
            "status":"READY","originalPropsFixed":10,
            "cameraOnly":True,"completedScenicPlates":2,
            "continuousOpaqueGround":True,"sourceSkyAndMeadowReused":True,
            "frames":records,"previewRelativeFolder":str(STILL_REL).replace("\\","/"),
            "sourceArtisticApproval":False,"videoRendered":False}
    manifest=(json.dumps(result,indent=2)+"\n").encode("utf8")
    receipt=base/"forest-scenic-v2-preview.json"
    if receipt.exists():
        if receipt.read_bytes()!=manifest:
            raise FileExistsError("V2 image QA receipt differs")
    else:
        with receipt.open("xb") as f: f.write(manifest)
    return result


def inspect(root: Path, label: str) -> dict:
    if label not in LABELS:
        raise ValueError("Invalid fixed V2 frame label")
    base = root.resolve() / STILL_REL
    receipt=json.loads((base/"forest-scenic-v2-preview.json").read_text("utf8"))
    rec=next(r for r in receipt["frames"] if r["label"] == label)
    path=base/rec["filename"]
    raw=path.read_bytes()
    if _sha(raw)!=rec["sha256"]:
        raise ValueError("V2 preview file changed")
    with Image.open(io.BytesIO(raw)) as img:
        if img.size!=(WIDTH,HEIGHT): raise ValueError("V2 preview dimensions wrong")
        thumb=img.convert("RGB")
        thumb.thumbnail((640,360), Image.Resampling.LANCZOS)
        b=io.BytesIO()
        thumb.save(b,format="JPEG",quality=80)
    return {"status":"READY","label":label,"sourcePNGVerified":True,
            "frameSHA256":rec["sha256"],"width":WIDTH,"height":HEIGHT,
            "sampleBase64":base64.b64encode(b.getvalue()).decode("ascii"),
            "sampleMimeType":"image/jpeg","videoRendered":False}


@router.post("/api/v1/media/forest-approach-b-v2/scenic-preview-render")
def render_route():
    try:
        return render(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409,detail=str(e)) from e
    except (ValueError,OSError,RuntimeError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/scenic-preview-inspect/{label}")
def inspect_route(label: str):
    try:
        return inspect(Path(os.getenv("MEDIA_ROOT","/app/generated")), label)
    except (ValueError,OSError,RuntimeError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e
