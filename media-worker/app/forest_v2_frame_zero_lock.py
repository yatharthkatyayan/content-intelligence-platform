"""Forest V2: reconstruct ONLY original camera-zero image, one source cutout per call.

No camera trajectories, video, arbitrary shifts, animated poses, RGB optimization,
or approval-by-metric. The meadow AND its scenic ground underlay are vertical XY
image planes at fixed Z; previous horizontal-world-floor code is not invoked.

Each step compares the cumulative scene to the exact owner-supplied original and
persists that stage's independent PNG and original-provenance/pose metadata.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from fastapi import APIRouter, HTTPException

from . import forest_approach_b_camera_v1 as v1
from . import forest_v2_visual_fit as fit
from .forest_v2_reference_alignment import (
    REF_SIZE, REF_PIXEL_SHA, locate_reference, pixel_sha, file_sha, _immutable,
)
from .forest_v2_source_faithful_gold import ASSET_FOLDER as GOLD_FOLDER
from .forest_v2_scenic_assets import RELATIVE as GENERATED_ASSETS
from .forest_v2_scene_builder import GROUND_NAME
from .forest_v2_scene_preview import Scene

from . import forest_v2_reference_hero_tree as hero_tree
from .forest_v2_source_faithful_gold import _world_from_source_box

router = APIRouter()
REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/frame-zero-layer-lock-v3")
CAMERA = v1.Camera(0.0, 0.0, 0.0)
GROUND_Z = 14.0
SCHEMA = "FOREST_V2_FIXED_INITIAL_XY_LAYER_PROGRESS_V3"
# Painter-style assembly at the reference camera only, without pretending to
# have verified any other viewpoint. Stage numbers are locked, never reordered.
STEPS = (
    ("sky", "sky"),
    ("mountains", "mountain_group"),
    ("forest", "mid_forest_group"),
    ("ground_underlay_xy", "ground_underlay_xy"),
    ("meadow_path_xy", "meadow_path_xy"),
    ("gold_tree_left", "olive_left_mid"),
    ("gold_tree_right", "olive_right_mid"),
    ("pine_left", "pine_left_mid"),
    ("boy", "walking_boy"),
    ("pine_right", "pine_right_frame"),
    ("olive_left_front", "olive_left_frame"),
    ("rocks_right", "rock_cluster_right"),
    ("rocks_left", "rock_cluster_left"),
)
TARGETS = {
    "mountain_group": (0, 305, 1672, 410),
    "mid_forest_group": (15, 414, 1642, 287),
    "olive_left_mid": (422, 400, 137, 250),
    "olive_right_mid": (1242, 269, 211, 390),
    "pine_left_mid": (231, 226, 210, 408),
    "walking_boy": (494, 274, 309, 537),
    "pine_right_frame": (1411, 58, 344, 610),
    "olive_left_frame": (-79, -53, 700, 759),
    "rock_cluster_right": (1175, 592, 470, 210),
    "rock_cluster_left": (-38, 682, 560, 319),
}


def _png(img: Image.Image) -> bytes:
    b = io.BytesIO()
    img.save(b, "PNG", optimize=True)
    return b.getvalue()


def _inputs(root: Path):
    # Exact hash identity is essential; per-pixel matching is not an approval gate.
    if fit.replay_verify(root)["status"] != "VISUAL_FIT_REPLAY_VERIFIED":
        raise ValueError("Pinned original gold scene has not been replayed")
    scene = fit._propose_scene(fit._gold_scene(root), "tree-wide")
    _, source_path = locate_reference(root)
    if source_path is None:
        raise ValueError("Original exact forest illustration is not available")
    with Image.open(source_path) as raw:
        ref = raw.convert("RGB")
        if raw.size != REF_SIZE or pixel_sha(raw) != REF_PIXEL_SHA:
            raise ValueError("Wrong original reference illustration")
    return scene, ref, file_sha(source_path)


def _plane(id: str, image: Image.Image, z: float) -> v1.Prop:
    """Image-aligned XY plane: maps each original pixel to same t=0 pixel."""
    w, h = REF_SIZE
    if image.size != REF_SIZE:
        raise ValueError("XY image plane must use exact original source canvas")
    return v1.Prop(id, id, z, 0.0, 0.0,
                   w*z/v1.FOCAL_REF, h*z/v1.FOCAL_REF, image.convert("RGBA"))


def _ground_underlay(image: Image.Image) -> Image.Image:
    """Preserve complete source-generated texture below the backdrop boundary.

    This is a photographic/illustration coverage proposal, NOT asserted as a
    visually approved ground cut. Review this step against the reference before
    moving to foreground props.
    """
    if image.size != REF_SIZE:
        raise ValueError("Unexpected source ground canvas")
    rgba = np.asarray(image.convert("RGBA")).copy()
    # Carefully feather the scenic band's transition into the ground; never
    # overlay the sky, mountain ridges or the upper forest with opaque green.
    ys = np.arange(REF_SIZE[1], dtype=np.float32)[:, None]
    band = np.clip((ys - 554.0) / 58.0, 0.0, 1.0)
    rgba[:, :, 3] = np.round(band * 255.0).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def _shift_at_camera_zero(p: v1.Prop, dx_px: float, dy_px: float) -> v1.Prop:
    """Bounded image-space pose correction; keep original depth and art."""
    if abs(dx_px)>120 or abs(dy_px)>80:
        raise ValueError("Unbounded source composition correction")
    return v1.Prop(p.id,p.asset,p.z,
                   p.x+dx_px*p.z/v1.FOCAL_REF,
                   p.y-dy_px*p.z/v1.FOCAL_REF,
                   p.width,p.height,p.rgba)


def _stage_image(scene: Scene, index: int, root: Path | None = None):
    label, id = STEPS[index]
    if id == "sky":
        # Original approved sky source, as a camera-facing XY plane.
        return _plane("sky", scene.world.sky, 1000.0)
    if id == "ground_underlay_xy":
        return _plane(id, _ground_underlay(scene.terrain), GROUND_Z)
    if id == "meadow_path_xy":
        return _plane(id, scene.meadow, GROUND_Z - 0.01)
    for p in (scene.far, scene.mid, *scene.objects):
        if p.id == id:
            if id == "mountain_group":
                return _shift_at_camera_zero(p, -85.0, 15.0)
            if id == "olive_left_frame":
                if root is None:
                    raise ValueError("Owner original reference cutout root is mandatory")
                folder = root / hero_tree.DEST
                meta = json.loads((folder / hero_tree.META_NAME).read_text("utf8"))
                cut = folder / hero_tree.ART_NAME
                if (meta["sourceReferencePixelSHA256"] != REF_PIXEL_SHA
                        or meta["cutoutId"] != id
                        or meta["z"] != p.z
                        or file_sha(cut) != meta["imageSHA256"]):
                    raise ValueError("Exact original front tree art not installed or fingerprint changed")
                with Image.open(cut) as image:
                    art = image.convert("RGBA")
                return _world_from_source_box(id, p.z, meta["sourceRegionPx"], art)
            return p
    raise ValueError("Missing required original illustrated cutout " + id)


def _layer_sha(root: Path, prop: v1.Prop) -> str:
    if prop.id == "sky":
        return file_sha(root / "images/scene-packs/pastoral-forest/approach-b-png-v1/source-png/sky_sun_clouds.png")
    if prop.id == "ground_underlay_xy":
        return file_sha(root / GENERATED_ASSETS / GROUND_NAME)
    if prop.id == "olive_left_frame":
        return file_sha(root / hero_tree.DEST / hero_tree.ART_NAME)
    if prop.id == "meadow_path_xy":
        return file_sha(root / "images/scene-packs/pastoral-forest/approach-b-png-v1/source-png/ground_meadow.png")
    if prop.id.startswith("olive_") and prop.id.endswith("_mid"):
        metadata = json.loads((root / GOLD_FOLDER / "gold-reference-candidate-depth-world-v1.json").read_text("utf8"))
        record = next(i for i in metadata["referenceDerivedCutouts"] if i["id"] == prop.id)
        return record["fileSHA256"]
    if prop.id in ("mountain_group", "mid_forest_group"):
        name = "mountains_far_complete_v2.png" if prop.id == "mountain_group" else "forest_mid_complete_v2.png"
        return file_sha(root / "images/scene-packs/pastoral-forest/approach-b-v2/derived" / name)
    return file_sha(root / "images/scene-packs/pastoral-forest/approach-b-png-v1/source-png" / (prop.asset + ".png"))


def _projected_box(p: v1.Prop):
    corners = [v1._project(v, CAMERA, REF_SIZE) for v in v1._vertical(p)]
    if any(v is None for v in corners):
        raise ValueError("Cutout missing at exact initial camera")
    xs, ys = [p[0] for p in corners], [p[1] for p in corners]
    return [round(min(xs), 3), round(min(ys), 3),
            round(max(xs), 3), round(max(ys), 3)]


def _compose(scene: Scene, through: int, root: Path):
    canvas = Image.new("RGBA", REF_SIZE, (0, 0, 0, 0))
    layers = []
    for i in range(through + 1):
        name, _ = STEPS[i]
        p = _stage_image(scene, i, root)
        if p.z <= 0:
            raise ValueError("XY card must be in front of camera")
        v1._composite_quad(canvas, p.rgba, v1._vertical(p), CAMERA, REF_SIZE)
        layers.append({"step": i, "name": name, "id": p.id,
                       "world": {"x": p.x, "y": p.y, "z": p.z,
                                 "width": p.width, "height": p.height},
                       "projectedScreenBoxPx": _projected_box(p),
                       "XYCameraFacing": True})
    if canvas.getextrema()[3][0] < 255:
        # Preserve the source sky behind any transparent alpha without
        # substituting a synthetic sky image or hard-coded matte color.
        fallback = scene.world.sky.convert("RGBA")
        fallback.alpha_composite(canvas)
        canvas = fallback
    return canvas.convert("RGB"), layers


def _names(index: int):
    slug = STEPS[index][0]
    stem = "step-%02d-%s" % (index, slug)
    return stem+".png", stem+".json"


def _load_verified_previous(folder: Path, index: int):
    if index <= 0:
        return None
    png_name, meta_name = _names(index-1)
    meta = json.loads((folder/meta_name).read_text("utf8"))
    if meta["schema"] != SCHEMA or meta["step"] != index-1:
        raise ValueError("Previous layer is not the expected stage")
    if file_sha(folder/png_name) != meta["frameSHA256"]:
        raise ValueError("Previously locked incremental image changed")
    return meta


def next_layer(root: Path) -> dict:
    root = root.resolve()
    scene, ref, reference_file_sha = _inputs(root)
    folder = root / REL
    folder.mkdir(parents=True, exist_ok=True)
    pending = next((i for i in range(len(STEPS)) if not (folder / _names(i)[1]).is_file()), None)
    if pending is None:
        return {"status": "ALL_LAYERS_COMPOSITED_REVIEW_FINAL_OPENING", "steps": len(STEPS),
                "relativeFolder": str(REL).replace("\\", "/"),
                "approved": False, "videoRendered": False}
    previous = _load_verified_previous(folder, pending)
    image, layers = _compose(scene, pending, root)
    index = pending
    png_name, meta_name = _names(index)
    raw = _png(image)
    _immutable(folder/png_name, raw)
    last = _stage_image(scene,index, root)
    details = {
        "schema": SCHEMA, "step": index, "stepLabel": STEPS[index][0],
        "sourceCutout": last.id, "sourceSHA256": _layer_sha(root,last),
        "exactReferencePixelSHA256": REF_PIXEL_SHA,
        "exactReferenceFileSHA256": reference_file_sha,
        "cameraPosition": [0.0, 0.0, 0.0], "cameraYawPitchRoll": [0.0,0.0,0.0],
        "groundIsXYPlaneNotHorizontal": True,
        "composedLayers": layers,
        "previousFrameSHA256": previous["frameSHA256"] if previous else None,
        "frameSHA256": hashlib.sha256(raw).hexdigest(),
        "originalImageComparisonRequired": True,
        "ownerVisuallyApproved": False,
        "isVideo": False,
    }
    _immutable(folder/meta_name, (json.dumps(details,sort_keys=True,indent=2)+"\n").encode())
    return {"status": "ONE_LAYER_WRITTEN_COMPARE_BEFORE_NEXT",
            "step": index, "total": len(STEPS), "name": STEPS[index][0],
            "sourceCutout": last.id, "world": layers[-1]["world"],
            "projectedScreenBoxPx": layers[-1]["projectedScreenBoxPx"],
            "groundIsXYPlaneNotHorizontal": True,
            "frameSHA256": details["frameSHA256"],
            "relativeFolder": str(REL).replace("\\", "/"),
            "ownerVisuallyApproved": False}


def inspect(root: Path, step: int, mode: str = "full") -> dict:
    if not isinstance(step,int) or step < 0 or step >= len(STEPS) or mode not in ("full","crop"):
        raise ValueError("Invalid fixed layer/preview mode")
    root = root.resolve()
    folder=root/REL
    file, meta_name = _names(step)
    info=json.loads((folder/meta_name).read_text("utf8"))
    if info["schema"] != SCHEMA or file_sha(folder/file) != info["frameSHA256"]:
        raise ValueError("Incremental reconstruction changed since source step")
    _, source_path=locate_reference(root)
    if source_path is None:
        raise ValueError("Missing exact original illustration")
    with Image.open(source_path) as original, Image.open(folder/file) as rendered:
        reference=original.convert("RGB")
        candidate=rendered.convert("RGB")
    if mode == "crop":
        box=TARGETS.get(STEPS[step][1])
        if box is not None:
            x,y,w,h=box
            l=max(0,x-45); t=max(0,y-45); r=min(REF_SIZE[0],x+w+45); b=min(REF_SIZE[1],y+h+45)
            if l<r and t<b:
                reference=reference.crop((l,t,r,b))
                candidate=candidate.crop((l,t,r,b))
    single_w = 460 if mode=="full" else 400
    ref_thumb=ImageOps.contain(reference,(single_w,290),Image.Resampling.LANCZOS)
    cand_thumb=ImageOps.contain(candidate,(single_w,290),Image.Resampling.LANCZOS)
    header=32
    canvas=Image.new("RGB",(2*single_w, max(ref_thumb.height,cand_thumb.height)+header+8), "#e9eef0")
    canvas.paste(ref_thumb,((single_w-ref_thumb.width)//2,header))
    canvas.paste(cand_thumb,(single_w+(single_w-cand_thumb.width)//2,header))
    painter=ImageDraw.Draw(canvas)
    painter.text((10,8),"ORIGINAL REFERENCE",fill="#17202e")
    painter.text((single_w+10,8),"AFTER LAYER %02d: %s" % (step,STEPS[step][0]),fill="#17202e")
    buffer=io.BytesIO()
    canvas.save(buffer, "JPEG", quality=49, optimize=True)
    return {"status":"READY", "step":step, "label":STEPS[step][0],
            "mode":mode,"referencePixelSHA256":REF_PIXEL_SHA,
            "frameSHA256":info["frameSHA256"],
            "imageMimeType":"image/jpeg",
            "sampleBase64":base64.b64encode(buffer.getvalue()).decode("ascii"),
            "approved":False}


def verify(root:Path)->dict:
    root=root.resolve()
    scene,_,_= _inputs(root)
    folder=root/REL
    count=0
    last=None
    for i in range(len(STEPS)):
        _,meta_name=_names(i)
        if not (folder/meta_name).is_file():
            break
        m=_load_verified_previous(folder,i)
        info=json.loads((folder/meta_name).read_text("utf8"))
        if info["previousFrameSHA256"] != (m["frameSHA256"] if m else None):
            raise ValueError("Incremental record linked to wrong previous image")
        raw=_png(_compose(scene,i,root)[0])
        if hashlib.sha256(raw).hexdigest()!=info["frameSHA256"]:
            raise ValueError("Incremental composition differs on reproducible replay")
        count+=1
        last=info["frameSHA256"]
    return {"status":"FRAME_ZERO_LAYER_REPLAY_VERIFIED", "stepsVerified":count,
            "allStagesComplete":count==len(STEPS), "latestOpeningSHA256":last,
            "groundIsXYPlaneNotHorizontal":True, "visuallyApproved":False}


@router.post("/api/v1/media/forest-approach-b-v2/frame-zero-next-layer")
def next_route():
    try:
        return next_layer(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e: raise HTTPException(status_code=409, detail=str(e)) from e
    except (OSError,ValueError,KeyError) as e: raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/frame-zero-inspect/{step}/{mode}")
def inspect_route(step:int,mode:str):
    try:
        return inspect(Path(os.getenv("MEDIA_ROOT","/app/generated")),step,mode)
    except (OSError,ValueError,KeyError) as e: raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/frame-zero-replay-verify")
def verify_route():
    try:
        return verify(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except (OSError,ValueError,KeyError) as e: raise HTTPException(status_code=400, detail=str(e)) from e
