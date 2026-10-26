"""Owner-Windows first-frame reference/silhouette QA and immutable depth snapshot.

No synthetic reference, remote download or silent approval. Pins the user's original
full-frame forest image to exact bytes/pixels. Placement suggestions are diagnostics,
NOT silent mutations to the approved V1 ten-cutout layout or previous videos.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path

import numpy as np
from fastapi import APIRouter, HTTPException
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from . import forest_approach_b_camera_v1 as v1
from . import forest_v2_scene_preview as v2
from .forest_v2_scene_builder import OUTPUT_REL
from .forest_png_scene_assets import DOWNLOADS

router = APIRouter()
REF_SIZE = (1672, 941)
REF_PIXEL_SHA = "63289a75e07b232627ebb2f85ca2185caa70228365c32cb9751c7f6df7cda908"
REF_FILE_SHA = "daff5382251dbcc9cba264ab36b1ffbcc42fc2044d6879b5a887f37a0b4f14da"
REF_LABEL = "Pastoral Walk Through Rolling Hills(4).png"
OUTPUT_RELATIVE = Path("images/scene-packs/pastoral-forest/approach-b-v2/reference-calibration")
SCHEMA = "FOREST_REFERENCE_SILHOUETTE_CALIBRATION_V1"
MAX_FILES = 6000
MAX_REFERENCE_BYTES = 12000000


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def pixel_sha(image: Image.Image) -> str:
    return hashlib.sha256(image.convert("RGBA").tobytes()).hexdigest()


def locate_reference(root: Path) -> tuple[dict, Path | None]:
    """Allowlisted owner mounts; only exact 1672x941 original content qualifies."""
    root = root.resolve()
    locations = ((root / "images", "generated/images", False),
                 (DOWNLOADS, "Downloads", True))
    checked = 0
    candidates = []
    for base, label, deep in locations:
        if not base.is_dir():
            continue
        files = base.rglob("*") if deep else base.iterdir()
        for p in files:
            checked += 1
            if checked > MAX_FILES:
                return ({"status": "SCAN_LIMIT", "scanned": MAX_FILES,
                         "referenceLocated": False}, None)
            if (not p.is_file() or p.is_symlink()
                    or p.suffix.lower() not in (".png", ".webp")
                    or (deep and len(p.relative_to(base).parts) > 4)):
                continue
            try:
                size = p.stat().st_size
                if not 15000 <= size <= MAX_REFERENCE_BYTES:
                    continue
                with Image.open(p) as im:
                    if im.size != REF_SIZE:
                        continue
                    original = pixel_sha(im) == REF_PIXEL_SHA
                    if original:
                        return ({"status": "READY", "referenceLocated": True,
                                 "referenceIdentity": "EXACT_ORIGINAL_PIXELS",
                                 "referencePixelSHA256": REF_PIXEL_SHA,
                                 "referenceFileSHA256": file_sha(p),
                                 "sourceLocation": label, "scanned": checked,
                                 "filename": p.name}, p)
                    if "pastoral" in p.stem.lower() or "rolling" in p.stem.lower():
                        candidates.append({"filename": p.name, "location": label,
                                           "sha256": file_sha(p), "pixelSha256": pixel_sha(im)})
            except (OSError, ValueError):
                continue
    return ({"status": "MISSING_EXACT_REFERENCE", "referenceLocated": False,
             "expectedFileSHA256": REF_FILE_SHA, "expectedPixelSHA256": REF_PIXEL_SHA,
             "expectedDimensions": list(REF_SIZE),
             "scanned": min(checked, MAX_FILES),
             "similarNamesUnverified": candidates[:8],
             "requiredAction": "Place the exact approved original complete illustration in the already mounted Windows generated/images root; do not substitute a scenic cutout."}, None)


def _alpha_mask(image: Image.Image) -> np.ndarray:
    return np.asarray(image.getchannel("A")) >= 96


def _boundary(mask: np.ndarray) -> np.ndarray:
    """One-pixel interior alpha silhouette; never the bounding rectangle."""
    inner = mask.copy()
    inner[1:, :] &= mask[:-1, :]
    inner[:-1, :] &= mask[1:, :]
    inner[:, 1:] &= mask[:, :-1]
    inner[:, :-1] &= mask[:, 1:]
    return mask & ~inner


def _reference_ink_edges(image: Image.Image) -> np.ndarray:
    """High-contrast reference-color edges, not a fabricated per-object mask."""
    rgb = np.asarray(image.convert("RGB"), dtype=np.int16)
    edge = np.zeros(rgb.shape[:2], dtype=bool)
    edge[:, 1:-1] |= np.max(np.abs(rgb[:, 2:] - rgb[:, :-2]), axis=2) >= 62
    edge[1:-1, :] |= np.max(np.abs(rgb[2:, :] - rgb[:-2, :]), axis=2) >= 62
    return np.asarray(Image.fromarray((edge * 255).astype("uint8")).filter(
        ImageFilter.MaxFilter(5))) > 0


def _bbox(mask: np.ndarray) -> list[int] | None:
    y, x = np.where(mask)
    if not len(x):
        return None
    return [int(x.min()), int(y.min()), int(x.max() + 1), int(y.max() + 1)]


def _score_shift(edge: np.ndarray, ref_edges: np.ndarray, dx: int, dy: int) -> float:
    y, x = np.nonzero(edge)
    if not len(x):
        return 0.0
    xx, yy = x + dx, y + dy
    ok = (xx >= 0) & (xx < edge.shape[1]) & (yy >= 0) & (yy < edge.shape[0])
    if not np.any(ok):
        return 0.0
    return float(np.count_nonzero(ref_edges[yy[ok], xx[ok]])) / len(x)


def _best_offset(edges: np.ndarray, reference_edges: np.ndarray) -> dict:
    baseline = _score_shift(edges, reference_edges, 0, 0)
    best = (baseline, 0, 0)
    # Coarse bounded search then local refinement, diagnostic only.
    for dy in range(-16, 17, 4):
        for dx in range(-16, 17, 4):
            score = _score_shift(edges, reference_edges, dx, dy)
            if score > best[0]:
                best = (score, dx, dy)
    for dy in range(max(-20,best[2]-3), min(20,best[2]+3)+1):
        for dx in range(max(-20,best[1]-3), min(20,best[1]+3)+1):
            score = _score_shift(edges, reference_edges, dx, dy)
            if score > best[0]:
                best = (score, dx, dy)
    return {"baselineOutlineAgreement": round(baseline, 4),
            "candidateOutlineAgreement": round(best[0], 4),
            "suggestedShiftPx": [best[1], best[2]],
            "referenceComparison": "CONTRAST_EDGE_PROXIMITY_PROXY_NOT_GROUND_TRUTH_INSTANCE_MASK",
            "automaticallyApplied": False}


def _immutable(path: Path, data: bytes) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() or path.is_symlink():
        if path.is_symlink() or file_sha(path) != hashlib.sha256(data).hexdigest():
            raise FileExistsError("Cannot overwrite forest reference calibration: " + path.name)
        return "REUSED_IDENTICAL"
    with path.open("xb") as f:
        f.write(data)
    return "CREATED"


def build_calibration(root: Path, reference: Image.Image,
                      reference_file_hash: str, actual_ref_name: str) -> tuple[dict, dict[str, Image.Image]]:
    root = root.resolve()
    if reference.size != REF_SIZE or pixel_sha(reference) != REF_PIXEL_SHA:
        raise ValueError("Not the exact approved reference image")
    scene = v2.load_scene(root)
    snapshot = json.loads(v1.VEC_LAYOUT.read_text("utf8"))
    opening = v2.frame(scene, 0.0, REF_SIZE)
    original = reference.convert("RGB")
    rgba = original.convert("RGBA")
    edge_reference = _reference_ink_edges(original)

    # Reproject EACH fixed source cutout separately through the actual 55° renderer.
    projected = {}
    alpha_by_id = {}
    for p in scene.world.props:
        source_prop = next(x for x in (scene.far, scene.mid) if x.id == p.id) if p.id in ("mountain_group", "mid_forest_group") else p
        target = Image.new("RGBA", REF_SIZE, (0, 0, 0, 0))
        v1._composite_quad(target, source_prop.rgba, v1._vertical(source_prop),
                           v1.Camera(0,0,0), REF_SIZE)
        alpha_by_id[p.id] = _alpha_mask(target)
        projected[p.id] = source_prop

    objects = []
    # Mask projected silhouette sections obscured by *nearer* cutouts.
    for p in scene.world.props:
        mask = alpha_by_id[p.id]
        visible = mask.copy()
        for near in scene.world.props:
            if near.z < p.z:
                visible &= ~alpha_by_id[near.id]
        outline = _boundary(mask) & visible
        score = _best_offset(outline, edge_reference)
        layout = next(i for i in snapshot["worldProps"] if i["id"] == p.id)
        pose = projected[p.id]
        objects.append({
            "id": p.id, "sourceAsset": p.asset,
            "depth": p.z,
            "world": {"x": pose.x,"y":pose.y,"z":pose.z,
                      "width":pose.width,"height":pose.height},
            "targetReferenceBoxPx": layout["visualBoxPx"],
            "actualProjectedSilhouetteBoxPx": _bbox(mask),
            "visibleReferenceTestPixels": int(outline.sum()),
            "referenceOutlineScore": score,
            "referenceInstanceMaskAvailable": False,
            "sourceAssetSHA256": scene.world.source_sha256[p.asset + ".png"],
            "placementApproved": False
        })

    composite_a = np.asarray(original, dtype=np.int16)
    composite_b = np.asarray(opening, dtype=np.int16)
    mae = float(np.abs(composite_a-composite_b).mean())
    blend = Image.blend(original, opening, 0.5)
    diff = ImageChops.difference(original, opening)
    # Magnified absolute diff for review; not an automatic match verdict.
    diff = diff.point(lambda x: min(255, x*3))
    highlighted = opening.copy()
    d = ImageDraw.Draw(highlighted)
    for object_data in objects:
        b = object_data["actualProjectedSilhouetteBoxPx"]
        if b:
            d.rectangle(b, outline="#ee623e", width=2)
            d.text((max(0,b[0]),max(0,b[1]-14)),object_data["id"],fill="#151515",stroke_fill="#ffffff",stroke_width=2)
    compare = Image.new("RGB", (REF_SIZE[0]*2, REF_SIZE[1]), "#ffffff")
    compare.paste(original, (0,0))
    compare.paste(highlighted, (REF_SIZE[0],0))

    result = {
        "schema": SCHEMA, "status": "CANDIDATE_AWAITING_VISUAL_APPROVAL",
        "reference": {"filename":actual_ref_name, "sha256": reference_file_hash,
                      "pixelSHA256": REF_PIXEL_SHA,"size":list(REF_SIZE)},
        "sourceLayout": {"path": "media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json",
                         "sha256": hashlib.sha256(v1.VEC_LAYOUT.read_bytes()).hexdigest()},
        "sceneWorldFingerprint": scene.world.world_fingerprint,
        "camera": snapshot["openingCamera"], "propsImmutable": True,
        "coordinateFrame": "Y_UP_Z_FORWARD_55_DEGREE_CAMERA",
        "allDepthsAndWorldCoordinatesPersisted": True,
        "objects": objects,
        "composition": {"MAE_RGB_0_TO_255":round(mae,3),
                        "pixelIdentical":bool(np.array_equal(composite_a,composite_b)),
                        "comparison":"FULL_IMAGE_DIFFERENCE_INCLUDES_INTENDED_SCENIC_EXTENSIONS"},
        "silhouettePolicy": "REVIEW_EACH_VISIBLE_OUTLINE_VS_REFERENCE_NOT_BBOX_ONLY",
        "fitMethod": "BOUNDED_TRANSLATION_SUGGESTION_NO_AUTOMATIC_WORLD_MUTATION",
        "referenceHasPerInstanceSegmentation": False,
        "geometryVerified": False, "silhouettesApproved": False,
        "artisticApproved": False, "videoRendered": False,
    }
    pictures = {"reference.png":original, "projected.png":opening,
                "reference-vs-projected.png":compare,
                "half-blend.png":blend, "difference-3x.png":diff}
    return result, pictures


def calibrate(root: Path) -> dict:
    root = root.resolve()
    status, path = locate_reference(root)
    if path is None:
        raise ValueError("Exact approved full-scene reference missing on Windows: "
                         + json.dumps(status))
    with Image.open(path) as image:
        report, pictures = build_calibration(root,image,file_sha(path),path.name)
    folder = root / OUTPUT_RELATIVE / ("ref-"+REF_PIXEL_SHA[:16])
    artifacts = {}
    for name, image in pictures.items():
        stream = io.BytesIO()
        image.save(stream,format="PNG",optimize=True)
        data = stream.getvalue()
        _immutable(folder/name,data)
        artifacts[name] = {"sha256":hashlib.sha256(data).hexdigest(),
                           "size":list(image.size)}
    report["artifacts"] = artifacts
    manifest = (json.dumps(report, indent=2, sort_keys=True)+"\n").encode("utf8")
    _immutable(folder/"replayable-world-depth-snapshot.json",manifest)
    return {"status": report["status"],
            "reference": report["reference"],
            "sourceWorldFingerprint": report["sceneWorldFingerprint"],
            "objectsRecorded":len(report["objects"]),
            "perObjectDepths": [{"id":x["id"],"z":x["depth"],"world":x["world"],
                                 "outlineScore":x["referenceOutlineScore"]}
                                for x in report["objects"]],
            "compositeMAE":report["composition"]["MAE_RGB_0_TO_255"],
            "relativeFolder":str((OUTPUT_RELATIVE/("ref-"+REF_PIXEL_SHA[:16]))).replace("\\","/"),
            "artifactHashes":artifacts,
            "silhouetteApproved":False,"videoRendered":False}


def replay_verify(root: Path) -> dict:
    """Prove frozen snapshot recreates the same opening with original assets."""
    root = root.resolve()
    folder = root / OUTPUT_RELATIVE / ("ref-"+REF_PIXEL_SHA[:16])
    path = folder/"replayable-world-depth-snapshot.json"
    if not path.is_file() or path.is_symlink():
        raise ValueError("No reference-calibrated scene snapshot exists")
    report = json.loads(path.read_text("utf8"))
    if report["schema"] != SCHEMA or report["reference"]["pixelSHA256"] != REF_PIXEL_SHA:
        raise ValueError("Reference scene snapshot has wrong source identity")
    if hashlib.sha256(v1.VEC_LAYOUT.read_bytes()).hexdigest() != report["sourceLayout"]["sha256"]:
        raise ValueError("Opening layout changed since depth snapshot")
    scene = v2.load_scene(root)
    if scene.world.world_fingerprint != report["sceneWorldFingerprint"]:
        raise ValueError("Scene/source fingerprint changed since depth snapshot")
    expected = {a["id"]: a for a in report["objects"]}
    actual = {p.id: p for p in (scene.far, scene.mid, *scene.objects)}
    if len(expected) != 10 or set(expected) != set(actual):
        raise ValueError("Snapshot/world object count or instance IDs changed")
    for ident, old in expected.items():
        p = actual[ident]
        fields = {"x":p.x,"y":p.y,"z":p.z,"width":p.width,"height":p.height}
        if old["world"] != fields or old["depth"] != p.z:
            raise ValueError("World XYZ/size mismatch: " + ident)
    im=v2.frame(scene,0.0,REF_SIZE)
    b=io.BytesIO()
    im.save(b,format="PNG",optimize=True)
    if hashlib.sha256(b.getvalue()).hexdigest() != report["artifacts"]["projected.png"]["sha256"]:
        raise ValueError("Reference opening projection changed on replay")
    return {"status":"REPLAY_VERIFIED","originalObjects":10,
            "camera":report["camera"],
            "worldFingerprint":report["sceneWorldFingerprint"],
            "referencePixelSHA256":REF_PIXEL_SHA,
            "openingImageSHA256":report["artifacts"]["projected.png"]["sha256"],
            "silhouetteApproved":report["silhouettesApproved"]}


def inspect_diagnostic(root: Path, name: str) -> dict:
    allowed={"reference", "projected", "reference-vs-projected",
             "half-blend", "difference-3x"}
    if name not in allowed:
        raise ValueError("Unknown calibration preview")
    folder=root.resolve()/OUTPUT_RELATIVE/("ref-"+REF_PIXEL_SHA[:16])
    manifest=json.loads((folder/"replayable-world-depth-snapshot.json").read_text("utf8"))
    png_name=name+".png"
    imagepath=folder/png_name
    raw=imagepath.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=manifest["artifacts"][png_name]["sha256"]:
        raise ValueError("Calibration preview checksum changed")
    with Image.open(io.BytesIO(raw)) as im:
        thumb=im.convert("RGB")
        thumb.thumbnail((560,260),Image.Resampling.LANCZOS)
        out=io.BytesIO()
        thumb.save(out,format="JPEG",quality=59,optimize=True)
    import base64
    return {"status":"READY","preview":name,"sourceSHA256":manifest["reference"]["sha256"],
            "imageSHA256":manifest["artifacts"][png_name]["sha256"],
            "sampleBase64":base64.b64encode(out.getvalue()).decode("ascii"),
            "sampleMimeType":"image/jpeg", "silhouetteApproved":False}


@router.get("/api/v1/media/forest-approach-b-v2/reference-replay-verify")
def replay_route():
    try:
        return replay_verify(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except (ValueError,OSError,KeyError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/reference-inspect/{name}")
def inspect_route(name: str):
    try:
        return inspect_diagnostic(Path(os.getenv("MEDIA_ROOT","/app/generated")),name)
    except (ValueError,OSError,KeyError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e


def suggest_reference_fitted_scene(root: Path) -> dict:
    """Versioned NON-APPROVED source-edge translation candidate.

    Only project onto reliable, clearly matching object contours. The
    mountain/far forest and mismatching sprites require source-faithful art,
    never arbitrary translation to a nearby unrelated line.
    """
    root=root.resolve()
    base=root/OUTPUT_RELATIVE/("ref-"+REF_PIXEL_SHA[:16])
    saved=json.loads((base/"replayable-world-depth-snapshot.json").read_text("utf8"))
    if saved["schema"]!=SCHEMA or saved["reference"]["pixelSHA256"]!=REF_PIXEL_SHA:
        raise ValueError("Verified parent reference alignment absent")
    _,refpath=locate_reference(root)
    if refpath is None:
        raise ValueError("Actual complete forest reference no longer mounted")
    scene=v2.load_scene(root)
    if scene.world.world_fingerprint!=saved["sceneWorldFingerprint"]:
        raise ValueError("Original fixed-scene fingerprint changed")
    props_by_id={p["id"]:p for p in saved["objects"]}
    fitted=[]
    adjustments=[]
    for p in scene.objects:
        item=props_by_id[p.id]
        scores=item["referenceOutlineScore"]
        shift=scores["suggestedShiftPx"]
        allowed=(scores["candidateOutlineAgreement"]>=0.65
                 and scores["candidateOutlineAgreement"]-scores["baselineOutlineAgreement"]>=0.15
                 and item["visibleReferenceTestPixels"]>=100
                 and max(map(abs,shift))<=18)
        if allowed:
            dx,dy=shift
            change=v1.Prop(p.id,p.asset,p.z,
                           p.x+dx*p.z/v1.FOCAL_REF,
                           p.y-dy*p.z/v1.FOCAL_REF,
                           p.width,p.height,p.rgba)
            fitted.append(change)
            adjustments.append({"id":p.id,"pixelShift":[dx,dy],
                "relativeWorldShift":[dx*p.z/v1.FOCAL_REF,-dy*p.z/v1.FOCAL_REF],
                "edgeScoreBefore":scores["baselineOutlineAgreement"],
                "edgeScoreAtCandidate":scores["candidateOutlineAgreement"]})
        else:
            fitted.append(p)
    if not adjustments:
        raise ValueError("No reliably matching outline is safe for geometric fitting")
    from dataclasses import replace
    candidate=replace(scene,objects=tuple(fitted))
    actual=v2.frame(candidate,0.0,REF_SIZE)
    with Image.open(refpath) as source:
        original=source.convert("RGB")
    before=v2.frame(scene,0.0,REF_SIZE)
    ref_arr=np.asarray(original,dtype=np.int16)
    old_mae=float(np.abs(ref_arr-np.asarray(before,dtype=np.int16)).mean())
    new_mae=float(np.abs(ref_arr-np.asarray(actual,dtype=np.int16)).mean())
    overlay=Image.blend(original,actual,0.5)
    pictures={"fit-candidate.png":actual,"fit-half-blend.png":overlay}
    hashes={}
    for name,image in pictures.items():
        stream=io.BytesIO()
        image.save(stream,format="PNG",optimize=True)
        raw=stream.getvalue()
        _immutable(base/name,raw)
        hashes[name]=hashlib.sha256(raw).hexdigest()
    all_objects=(candidate.far,candidate.mid,*candidate.objects)
    world={p.id:{"id":p.id,"asset":p.asset,"x":p.x,"y":p.y,"z":p.z,
                 "width":p.width,"height":p.height} for p in all_objects}
    report={"schema":"FOREST_V2_GEOMETRIC_FIT_CANDIDATE_V1",
            "status":"PARTIAL_SHAPE_FIT_NOT_APPROVED",
            "referencePixelSHA256":REF_PIXEL_SHA,
            "referenceFileSHA256":file_sha(refpath),
            "parentManifestSHA256":file_sha(base/"replayable-world-depth-snapshot.json"),
            "camera":saved["camera"],"objects":world,
            "automaticAdjustmentsAppliedToCANDIDATEOnly":adjustments,
            "unresolvedCutoutIds":[p.id for p in scene.world.props
                                   if p.id not in {a["id"] for a in adjustments}],
            "originalRenderMAE":round(old_mae,3),"candidateRenderMAE":round(new_mae,3),
            "openingHashes":hashes,"originalAssetsIntact":True,
            "silhouetteApproved":False,"usableForFinalVideo":False}
    raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode("utf8")
    _immutable(base/"reference-geometric-fit-candidate-v1.json",raw)
    return {"status":report["status"],"adjustedCount":len(adjustments),
            "adjustments":adjustments,
            "unresolvedCount":len(report["unresolvedCutoutIds"]),
            "unresolvedIDs":report["unresolvedCutoutIds"],
            "originalMAE":report["originalRenderMAE"],
            "candidateMAE":report["candidateRenderMAE"],
            "worldCoordinatesSaved":len(world),
            "manifestSHA256":hashlib.sha256(raw).hexdigest(),
            "relativeFolder":str(OUTPUT_RELATIVE/("ref-"+REF_PIXEL_SHA[:16])).replace("\\","/"),
            "silhouetteApproved":False, "videoRendered":False}


@router.post("/api/v1/media/forest-approach-b-v2/reference-fit-candidate")
def fit_route():
    try:
        return suggest_reference_fitted_scene(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409,detail=str(e)) from e
    except (ValueError,OSError,KeyError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/reference-fit-inspect/{name}")
def fit_inspect_route(name: str):
    try:
        if name not in ("fit-candidate","fit-half-blend"):
            raise ValueError("Unknown fixed candidate preview")
        root=Path(os.getenv("MEDIA_ROOT","/app/generated")).resolve()
        folder=root/OUTPUT_RELATIVE/("ref-"+REF_PIXEL_SHA[:16])
        report=json.loads((folder/"reference-geometric-fit-candidate-v1.json").read_text("utf8"))
        png=folder/(name+".png")
        raw=png.read_bytes()
        image_sha=hashlib.sha256(raw).hexdigest()
        if image_sha!=report["openingHashes"][png.name]:
            raise ValueError("Reference-fit candidate PNG hash changed")
        with Image.open(io.BytesIO(raw)) as im:
            im=im.convert("RGB")
            im.thumbnail((560,260),Image.Resampling.LANCZOS)
            output=io.BytesIO()
            im.save(output,format="JPEG",quality=58,optimize=True)
        import base64
        return {"status":"READY","name":name,"imageSHA256":image_sha,
                "sampleBase64":base64.b64encode(output.getvalue()).decode("ascii"),
                "sampleMimeType":"image/jpeg","approved":False}
    except (ValueError,OSError,KeyError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e


def object_reference_review(root: Path, object_id: str) -> dict:
    """Native-coordinate, small JPEG per-object original vs two 2.5D states.

    This is visual QA only. Mask/contour match is NOT claimed by a crop alone.
    """
    folder=root.resolve()/OUTPUT_RELATIVE/("ref-"+REF_PIXEL_SHA[:16])
    initial=json.loads((folder/"replayable-world-depth-snapshot.json").read_text("utf8"))
    objects={o["id"]:o for o in initial["objects"]}
    if object_id not in objects:
        raise ValueError("Unknown fixed original cutout instance")
    item=objects[object_id]
    box=item["actualProjectedSilhouetteBoxPx"]
    t=item["targetReferenceBoxPx"]
    if not box or not t:
        raise ValueError("Object silhouette missing or authored reference box missing")
    left=max(0,min(box[0],t[0])-38)
    top=max(0,min(box[1],t[1])-38)
    right=min(REF_SIZE[0],max(box[2],t[0]+t[2])+38)
    bottom=min(REF_SIZE[1],max(box[3],t[1]+t[3])+38)
    if right<=left or bottom<=top:
        raise ValueError("Expected object ROI outside reference")
    original_path=folder/"reference.png"
    current_path=folder/"projected.png"
    candidate_path=folder/"fit-candidate.png"
    # All three panels use EXACTLY the same crop rectangle. The fitting
    # candidate is a separate immutable diagnostic, not our source scene.
    with Image.open(original_path) as im: source=im.convert("RGB").crop((left,top,right,bottom))
    with Image.open(current_path) as im: before=im.convert("RGB").crop((left,top,right,bottom))
    if candidate_path.is_file():
        candidate_report=json.loads((folder/"reference-geometric-fit-candidate-v1.json").read_text("utf8"))
        if file_sha(candidate_path)!=candidate_report["openingHashes"]["fit-candidate.png"]:
            raise ValueError("Geometric fit candidate image hash changed")
        with Image.open(candidate_path) as im:
            after=im.convert("RGB").crop((left,top,right,bottom))
        adjusted=object_id in {a["id"] for a in candidate_report["automaticAdjustmentsAppliedToCANDIDATEOnly"]}
    else:
        after=before.copy()
        adjusted=False
    import base64
    from PIL import ImageOps
    result=Image.new("RGB",(720,310),"#eaf0ef")
    draw=ImageDraw.Draw(result)
    panels=(("REFERENCE",source),("CURRENT",before),("FIT CANDIDATE",after))
    for index,(title,picture) in enumerate(panels):
        thumb=ImageOps.contain(picture,(232,274),Image.Resampling.LANCZOS)
        x=index*240+(240-thumb.width)//2
        y=30+(274-thumb.height)//2
        result.paste(thumb,(x,y))
        draw.text((index*240+12,8),title,fill="#253c4d")
    out=io.BytesIO()
    result.save(out,format="JPEG",quality=46,optimize=True)
    return {"status":"READY","objectId":object_id,"referenceCropPx":[left,top,right,bottom],
            "referencePixelSHA256":REF_PIXEL_SHA,
            "authoredBoxPx":t,"projectedSilhouetteBoxPx":box,
            "referenceOutlineScore":item["referenceOutlineScore"],
            "candidateShiftApplied":adjusted,"imageWidth":720,"imageHeight":310,
            "sampleBase64":base64.b64encode(out.getvalue()).decode("ascii"),
            "sampleMimeType":"image/jpeg","silhouetteApproved":False}


@router.get("/api/v1/media/forest-approach-b-v2/reference-object-inspect/{object_id}")
def reference_object_inspect_route(object_id: str):
    try:
        return object_reference_review(Path(os.getenv("MEDIA_ROOT","/app/generated")),object_id)
    except (ValueError,OSError,KeyError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e


@router.get("/api/v1/media/forest-approach-b-v2/reference-discover")
def discover_route():
    return locate_reference(Path(os.getenv("MEDIA_ROOT","/app/generated")))[0]


@router.post("/api/v1/media/forest-approach-b-v2/reference-calibrate")
def calibrate_route():
    try:
        return calibrate(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as error:
        raise HTTPException(status_code=409,detail=str(error)) from error
    except (ValueError,OSError) as error:
        raise HTTPException(status_code=400,detail=str(error)) from error


@router.get("/api/v1/media/forest-approach-b-v2/reference-status")
def status_route():
    root = Path(os.getenv("MEDIA_ROOT","/app/generated"))
    folder = root / OUTPUT_RELATIVE / ("ref-"+REF_PIXEL_SHA[:16])
    manifest = folder / "replayable-world-depth-snapshot.json"
    if not manifest.is_file() or manifest.is_symlink():
        return {"status":"NOT_CALIBRATED","referencePixelSHA256":REF_PIXEL_SHA}
    report = json.loads(manifest.read_text("utf8"))
    return {"status":report["status"],"reference":report["reference"],
            "objects":[{"id":p["id"],"depth":p["depth"],"world":p["world"],
                        "approved":p["placementApproved"]} for p in report["objects"]],
            "replayable":True,"silhouetteApproved":report["silhouettesApproved"],
            "manifestSHA256":file_sha(manifest)}
