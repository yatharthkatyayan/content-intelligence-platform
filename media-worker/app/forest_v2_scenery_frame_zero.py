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
REL = Path("images/scene-packs/pastoral-forest/approach-b-v2/scenery-only-reference-v7")
VERSION = "FOREST_V2_REFERENCE_VISIBLE_SCENERY_FIVE_XY_CARDS_V7"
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
    return cv2.dilate(mask,np.ones((111,111),np.uint8),iterations=1)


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


def _source_registered_backplate(reference: Image.Image,
                                 bases: tuple[Image.Image, ...],
                                 excluded: np.ndarray) -> Image.Image:
    """Restore the scene underneath removed figures without skyline fog.

    The owner reference supplies every exposed pixel. For the unseen regions
    behind foreground subjects, first paint a CLEAN source-sampled sky; then
    lay the real transparent mountain, forest and meadow art on top in its
    natural painter order. Never use rectangular pixel bands, global RGB error
    gates or a guessed linear sky-vs-mountain blur: those created the V3/V4
    horizontal dark stripe. The existing artwork alpha edges own each shape.
    """
    if len(bases) != 5:
        raise ValueError("Exactly five source scenic cards are required")
    source = np.asarray(reference.convert("RGB"), dtype=np.float32)
    mask = np.asarray(excluded, dtype=np.uint8)
    if source.shape != (REF_SIZE[1], REF_SIZE[0], 3) or mask.shape != source.shape[:2]:
        raise ValueError("Scenery and exclusion must share reference coordinates")

    red, green, blue = source[:, :, 0], source[:, :, 1], source[:, :, 2]
    # Upper 270 original rows are verified blue sky in the actual owner
    # artwork. BELOW that, blue/teal distant mountains satisfy the old colour
    # classifier and contaminate the "sky" estimate with green horizon bands.
    # Sample ONLY the upper source sky, then extend it behind hidden figures.
    true_upper_sky = np.arange(REF_SIZE[1])[:, None] < 270
    source_sky = ((mask == 0) & true_upper_sky & (blue > red + 9)
                  & (green > red + 6) & (red >= 105)
                  & (red <= 215) & (blue >= green - 12))
    rows = []
    for yi in range(REF_SIZE[1]):
        samples = source[yi][source_sky[yi]]
        if samples.shape[0] >= 25:
            rows.append((yi, np.median(samples, axis=0)))
    if len(rows) < 30:
        raise ValueError("Pinned original has insufficient clean sky evidence")
    ys = np.asarray([y for y, _ in rows], dtype=np.float32)
    rgb = np.asarray([p for _, p in rows], dtype=np.float32)
    row_values = np.arange(REF_SIZE[1], dtype=np.float32)
    sky_rows = np.stack(
        [np.interp(row_values, ys, rgb[:, channel]) for channel in range(3)],
        axis=-1)
    sky_rows = cv2.GaussianBlur(sky_rows[:, None, :],
                                (1, 41), 0)[:, 0, :]
    sky_image = np.broadcast_to(sky_rows[:, None, :], source.shape)
    clean_sky = Image.fromarray(
        np.clip(np.rint(sky_image), 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # Importantly, DO NOT composite the provisional full-image sky asset:
    # its hidden subject-coloured ink was the source of ghost shapes. Mount,
    # treeline and terrain have real alpha masks with genuine ridge contours.
    for card in bases[1:]:
        if card.size != REF_SIZE:
            raise ValueError("Scenery art not aligned to pinned reference")
        clean_sky.alpha_composite(card.convert("RGBA"))

    if clean_sky.getextrema()[3] != (255, 255):
        raise ValueError("Source-derived sky failed to cover full initial frame")
    underpaint = np.asarray(clean_sky.convert("RGB"), dtype=np.float32)

    # Manual art-direction correction measured from the ACTUAL 950x535 owner
    # Windows V5 still (issue #7783), not inferred from RGB/MAE optimisation:
    # derived mountain/forest cards contain a flat opaque green sky band.
    # Trace the visible top envelope of the mountains and pine from that
    # image, and reject ONLY the invalid backing ABOVE those silhouettes.
    # Drawing this silhouette back in native 1672x941 screen coordinates
    # produces crisp illustrated hills, not a horizontal fog/hard rectangle.
    ridge_samples = (
        (0,285),(80,252),(160,217),(250,251),(330,278),
        (420,311),(480,276),(620,178),(710,252),
        (790,285),(875,235),(925,295),(950,323),
    )
    sx = np.asarray([x * REF_SIZE[0] / 950.0 for x, _ in ridge_samples],
                    dtype=np.float32)
    sy = np.asarray([y * REF_SIZE[1] / 535.0 for _, y in ridge_samples],
                    dtype=np.float32)
    ridge = np.interp(np.arange(REF_SIZE[0], dtype=np.float32), sx, sy)
    yy = np.arange(REF_SIZE[1], dtype=np.float32)[:, None]
    # A 2-pixel outline-edge antialias, NOT a broad atmosphere blur.
    hills_visible = np.clip((yy - ridge[None, :] + 1.0) / 2.0, 0.0, 1.0)
    underpaint = (sky_image * (1.0 - hills_visible[..., None]) +
                  underpaint * hills_visible[..., None])

    # Feather only INSIDE the broad foreground exclusion, retaining exact
    # source pixels outside and the natural alpha silhouettes beneath it.
    inner_distance = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    weight = np.clip(inner_distance / 52.0, 0.0, 1.0)[..., None]
    result = np.rint(source * (1.0 - weight) +
                     underpaint * weight).clip(0, 255).astype(np.uint8)
    return Image.fromarray(result, "RGB")


def _semantic_layer_masks() -> tuple[np.ndarray, ...]:
    """Exclusive native-pixel scenic plates; together exactly cover frame 0.

    Boundaries are source-art-guided scenery *assignment*, not edges between
    differently coloured/rendered plates. Every card gets original-sized
    pixels and is positioned on its fixed world XY plane. Since all cards
    sample the SAME repaired backplate, even a boundary crossing a ridgeline
    cannot introduce a hard colour rectangle in the opening view.
    """
    w, h = REF_SIZE
    x = np.arange(w, dtype=np.float32)
    y = np.arange(h, dtype=np.float32)[:, None]
    # Assign the mountain ridge a nonrectangular ownership boundary; not a
    # new inferred 3D structure. All depths stay as in original scene.
    skyline = np.interp(x,
        [0, 170, 360, 575, 750, 1000, 1220, 1430, w - 1],
        [455, 433, 430, 455, 375, 335, 460, 414, 475])
    treeline = np.interp(x,
        [0, 310, 610, 1000, 1350, w - 1],
        [608, 625, 645, 652, 625, 640])
    grass_top = np.interp(x,
        [0, 550, 1100, w - 1], [740, 747, 743, 759])
    meadow_top = np.interp(x,
        [0, 550, 1100, w - 1], [788, 798, 795, 800])
    labels = np.zeros((h, w), dtype=np.uint8)
    labels[y >= skyline[None, :]] = 1
    labels[y >= treeline[None, :]] = 2
    labels[y >= grass_top[None, :]] = 3
    labels[y >= meadow_top[None, :]] = 4
    return tuple(np.where(labels == i, 255, 0).astype(np.uint8)
                 for i in range(5))


def _build_images(root: Path):
    root = root.resolve()
    _, reference_path = locate_reference(root)
    if reference_path is None or reference_path.is_symlink():
        raise ValueError("Pinned original reference unavailable on Windows media root")
    with Image.open(reference_path) as im:
        if im.size != REF_SIZE or pixel_sha(im) != REF_PIXEL_SHA:
            raise ValueError("Wrong source illustration; refuse scenery construction")
        reference = im.convert("RGB")

    bases = _scenic_bases(root)
    foreground = _foreground_mask()
    scenic = _source_registered_backplate(reference, bases, foreground)
    pixels = np.asarray(scenic)
    masks = _semantic_layer_masks()
    if len(masks) != len(STAGES):
        raise ValueError("Five scenery masks required")
    coverage = np.sum(np.stack(masks, axis=0) > 0, axis=0)
    if not np.all(coverage == 1):
        raise ValueError("Missing or overlapping scenery plane ownership")

    layers = []
    painting = Image.new("RGBA", REF_SIZE, (0, 0, 0, 0))
    for (name, z, _, _), alpha in zip(STAGES, masks):
        card = Image.fromarray(np.dstack([pixels, alpha]), "RGBA")
        plane = _plane(name, card, z)
        if plane.z != z or plane.x != 0 or plane.y != 0:
            raise ValueError("Every scenery cutout must be an upright XY plane")
        painting.alpha_composite(card)
        count = int(np.count_nonzero((foreground == 0) & (alpha > 0)))
        layers.append((name, plane, card, count))
    if painting.getextrema()[3] != (255, 255):
        raise ValueError("Scenery cutouts must compose to a fully opaque view")
    rebuilt = painting.convert("RGB")
    if not np.array_equal(np.asarray(rebuilt), pixels):
        raise ValueError("Initial scenery composition must replay the unified backdrop")
    return reference, rebuilt, layers, foreground, reference_path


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
        "sourcePolicy":"ONE_ORIGINAL_REGISTERED_BACKPLATE; FOREGROUND_SOFT_MATTE; FIVE_EXCLUSIVE_NATIVE_PIXEL_XY_SCENIC_PLATES",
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
    # Owner's strict V8 milestone: return ONLY the new source-faithful sky.
    # Preserve V7's five-card render() and all V1-V7 snapshots unchanged.
    from . import forest_v8_sky_frame_zero as sky_v8
    try:return sky_v8.render(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e:raise HTTPException(status_code=409,detail=str(e)) from e
    except (ValueError,OSError,KeyError) as e:raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-inspect/{view}")
def inspect_route(view:str):
    from . import forest_v8_sky_frame_zero as sky_v8
    try:return sky_v8.inspect(Path(os.getenv("MEDIA_ROOT","/app/generated")),view)
    except (ValueError,OSError,KeyError) as e:raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-verify")
def verify_route():
    from . import forest_v8_sky_frame_zero as sky_v8
    try:return sky_v8.verify(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except (ValueError,OSError,KeyError) as e:raise HTTPException(status_code=400,detail=str(e)) from e


# Approved V8 R3 background + configurable two-rock world XY foreground.
# One route deployment unlocks all subsequent pose-only iteration.
@router.post("/api/v1/media/forest-approach-b-v2/v8-rock-poses/render")
def v8_rock_pose_render(payload: dict):
    from . import forest_v8_complete_three_plane as v8
    try:
        return v8.render_rock_poses(Path(os.getenv("MEDIA_ROOT", "/app/generated")), payload)
    except FileExistsError as err:
        raise HTTPException(status_code=409, detail=str(err)) from err
    except (ValueError, OSError, KeyError, TypeError) as err:
        raise HTTPException(status_code=400, detail=str(err)) from err


@router.get("/api/v1/media/forest-approach-b-v2/v8-rock-poses/inspect/{revision}")
def v8_rock_pose_inspect(revision: str):
    from . import forest_v8_complete_three_plane as v8
    try:
        return v8.inspect_rock_poses(Path(os.getenv("MEDIA_ROOT", "/app/generated")), revision)
    except (ValueError, OSError, KeyError, TypeError) as err:
        raise HTTPException(status_code=400, detail=str(err)) from err


@router.get("/api/v1/media/forest-approach-b-v2/v8-rock-poses/verify/{revision}")
def v8_rock_pose_verify(revision: str):
    from . import forest_v8_complete_three_plane as v8
    try:
        return v8.verify_rock_poses(Path(os.getenv("MEDIA_ROOT", "/app/generated")), revision)
    except (ValueError, OSError, KeyError, TypeError) as err:
        raise HTTPException(status_code=400, detail=str(err)) from err


# Reusable, data-configured illustration decomposition, independent of subject.
@router.post("/api/v1/media/multiplane-scene/prepare-from-reference")
def configurable_multiplane_prepare_source(payload: dict):
    from . import multiplane_source_decompose as art
    try:
        return art.prepare(Path(os.getenv("MEDIA_ROOT", "/app/generated")), payload)
    except FileExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (ValueError, OSError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# The only future-facing static scene route: all PNG/SVG objects are JSON data.
@router.post("/api/v1/media/multiplane-scene/render")
def configurable_multiplane_render(payload: dict):
    from . import multiplane_scene_config as scenes
    try:
        return scenes.render(Path(os.getenv("MEDIA_ROOT", "/app/generated")), payload)
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError, KeyError, TypeError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/multiplane-scene/inspect/{revision}")
def configurable_multiplane_inspect(revision: str):
    from . import multiplane_scene_config as scenes
    try:
        return scenes.inspect(Path(os.getenv("MEDIA_ROOT", "/app/generated")), revision)
    except (ValueError, OSError, KeyError, TypeError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/multiplane-scene/verify/{revision}")
def configurable_multiplane_verify(revision: str):
    from . import multiplane_scene_config as scenes
    try:
        return scenes.verify(Path(os.getenv("MEDIA_ROOT", "/app/generated")), revision)
    except (ValueError, OSError, KeyError, TypeError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


# Generic scene camera movie (same source-hash-verified JSON cutouts as stills).
@router.post("/api/v1/media/multiplane-scene/camera-flight/render")
def configurable_multiplane_camera_flight_render(payload: dict):
    from . import multiplane_scene_config as scenes
    try:
        return scenes.render_camera_flight(Path(os.getenv("MEDIA_ROOT", "/app/generated")), payload)
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError, KeyError, TypeError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/multiplane-scene/camera-flight/inspect/{flight_id}/{which}")
def configurable_multiplane_camera_flight_inspect(flight_id: str, which: int):
    from . import multiplane_scene_config as scenes
    try:
        return scenes.inspect_camera_flight(Path(os.getenv("MEDIA_ROOT", "/app/generated")), flight_id, which)
    except (ValueError, OSError, KeyError, TypeError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/api/v1/media/multiplane-scene/camera-flight/verify/{flight_id}")
def configurable_multiplane_camera_flight_verify(flight_id: str):
    from . import multiplane_scene_config as scenes
    try:
        return scenes.verify_camera_flight(Path(os.getenv("MEDIA_ROOT", "/app/generated")), flight_id)
    except (ValueError, OSError, KeyError, TypeError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
