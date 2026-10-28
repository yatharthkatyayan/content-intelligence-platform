"""Approach B first CAMERA-ONLY Disney-style multiplane forest flight.

All original PNGs, plane poses, SVG-authored world placement, meadow and sky
stay immutable. One pinhole camera drives perspective. Meadow is a physically
horizontal static Y=GROUND_Y plane, projected using its exact planar homography
from the approved reference view. No independent object animation or drawn art.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from fastapi import APIRouter, HTTPException
from PIL import Image

from .forest_png_scene_assets import verify_installed

router = APIRouter()
NAME = "forest-approach-b-png-camera-only-multiplane-windows-v1.mp4"
FORMAT = "FOREST_APPROACH_B_CAMERA_ONLY_WORLD_PERSPECTIVE_V1"
REF_W, REF_H = 1672, 941
W, H, FPS, SECONDS = 1280, 720, 20, 6.0
FOV = 55.0
FOCAL_REF = (REF_W / 2) / math.tan(math.radians(FOV / 2))
FLOOR_Y = -1.30
SKY_Z = 1000.0
MAX_Z = 3.53
PREVIEW_T = (0.0, 1.5, 3.0, 4.5, 5.75)
SOURCE = Path("images/scene-packs/pastoral-forest/approach-b-png-v1/source-png")
VEC_LAYOUT = (Path(__file__).resolve().parent.parent /
              "assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json")
SOURCE_MANIFEST = (Path(__file__).resolve().parent.parent /
                   "assets/scene-packs/pastoral-forest/approach-b-png-v1/source-manifest.json")
PREVIEW_REL = Path("images/scene-packs/pastoral-forest/approach-b-camera-v1/preview")


@dataclass(frozen=True)
class Camera:
    x: float
    y: float
    z: float
    yaw: float = 0.0
    pitch_down: float = 0.0
    roll: float = 0.0


@dataclass(frozen=True)
class Prop:
    id: str
    asset: str
    z: float
    x: float
    y: float
    width: float
    height: float
    rgba: Image.Image


@dataclass
class World:
    props: tuple[Prop, ...]
    ground: Image.Image
    sky: Image.Image
    layout_sha256: str
    source_sha256: dict[str, str]
    world_fingerprint: str


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def camera_at(t: float) -> Camera:
    """Single continuous advance, smooth acceleration/braking, modest XY."""
    u = max(0.0, min(1.0, t / SECONDS))
    q = u * u * (3 - 2 * u)
    return Camera(x=0.14 * q, y=0, z=MAX_Z * q)


def _bbox_alpha(image: Image.Image) -> tuple[int, int, int, int]:
    alpha = image.getchannel("A").point(lambda a: 255 if a >= 64 else 0)
    box = alpha.getbbox()
    if box is None or box[2] - box[0] < 4 or box[3] - box[1] < 4:
        raise ValueError("Source alpha silhouette missing")
    return box


def load_world(root: Path) -> World:
    root = root.resolve()
    status = verify_installed(root)
    if status["status"] != "READY":
        raise ValueError("Original nine Windows PNG sources not installed/verified")
    layout_bytes = VEC_LAYOUT.read_bytes()
    layout = json.loads(layout_bytes)
    manifest = json.loads(SOURCE_MANIFEST.read_text("utf8"))
    if (layout["referenceSize"] != [REF_W, REF_H]
        or not layout["propsImmutable"]
        or len(layout["worldProps"]) != 10
        or len(manifest["items"]) != 9
        or abs(layout["openingCamera"]["horizontalFovDegrees"] - FOV) > 1e-7):
        raise ValueError("Unexpected approved static world specification")
    source_images = {}
    digests = {}
    for item in manifest["items"]:
        filename = item["name"]
        file = root / SOURCE / filename
        actual_sha = sha(file)
        # Import-verified status above permits exact pixel copies or approved
        # pixel-identical lossless PNG recompressions.
        with Image.open(file) as img:
            if img.size != (item["width"], item["height"]):
                raise ValueError("Original source dimensions changed " + filename)
            rgba = img.convert("RGBA")
            expected_pixel_sha = hashlib.sha256(img.convert(item["mode"]).tobytes()).hexdigest()
        if expected_pixel_sha != item["pixelSha256"]:
            raise ValueError("Original source pixel checksum changed " + filename)
        source_images[filename.removesuffix(".png")] = rgba
        digests[filename] = actual_sha
    props = []
    for p in layout["worldProps"]:
        world = p["world"]
        if world["z"] != p["depth"] or world["width"] <= 0 or world["height"] <= 0:
            raise ValueError("Invalid static world quad")
        raw = source_images[p["asset"]]
        cropped = raw.crop(_bbox_alpha(raw))
        props.append(Prop(p["id"], p["asset"], float(p["depth"]),
                          float(world["x"]), float(world["y"]),
                          float(world["width"]), float(world["height"]), cropped))
    ordered = tuple(sorted(props, key=lambda p: p.z, reverse=True))
    seed = (hashlib.sha256(layout_bytes).hexdigest() +
            json.dumps(digests, sort_keys=True) +
            json.dumps([(p.id,p.x,p.y,p.z,p.width,p.height) for p in ordered]))
    return World(ordered, source_images["ground_meadow"], source_images["sky_sun_clouds"],
                 hashlib.sha256(layout_bytes).hexdigest(), digests,
                 hashlib.sha256(seed.encode("utf8")).hexdigest())


def _focal(size: tuple[int, int]) -> float:
    return FOCAL_REF * size[0] / REF_W


def _project(v: tuple[float, float, float], cam: Camera,
             size: tuple[int, int]) -> tuple[float, float] | None:
    dx, dy, dz = v[0]-cam.x, v[1]-cam.y, v[2]-cam.z
    yaw, pitch = math.radians(cam.yaw), math.radians(cam.pitch_down)
    # One physically global yaw+pitch pose; never rotate individual quads.
    ax = math.cos(yaw)*dx - math.sin(yaw)*dz
    az = math.sin(yaw)*dx + math.cos(yaw)*dz
    ay = math.cos(pitch)*dy + math.sin(pitch)*az
    zz = -math.sin(pitch)*dy + math.cos(pitch)*az
    if zz <= 0.06:
        return None
    f = _focal(size)
    sx, sy = f*ax/zz, -f*ay/zz
    # Roll rotates the VIEW as one camera pose, never the underlying art cards.
    # At roll=0 this is pixel-identical to previous approved forest previews.
    if cam.roll:
        theta = math.radians(cam.roll)
        co, si = math.cos(theta), math.sin(theta)
        sx, sy = co*sx - si*sy, si*sx + co*sy
    return size[0]/2 + sx, size[1]/2 + sy


def _reference_floor(x: float, y: float) -> tuple[float, float, float]:
    """Inverse pinhole projection from the ORIGINAL view onto the ground."""
    if y <= REF_H/2 + 0.01:
        raise ValueError("Ground is behind reference horizon")
    z = -FLOOR_Y * FOCAL_REF / (y - REF_H/2)
    return ((x - REF_W/2)*z/FOCAL_REF, FLOOR_Y, z)


def _homography(dst: list[tuple[float, float]],
                src: list[tuple[float, float]]) -> tuple[float, ...]:
    """PIL inverse perspective mapping: output pixels -> native asset UV."""
    rows, b = [], []
    for (x,y),(u,v) in zip(dst,src):
        rows.append([x,y,1,0,0,0,-u*x,-u*y]); b.append(u)
        rows.append([0,0,0,x,y,1,-v*x,-v*y]); b.append(v)
    h = np.linalg.solve(np.asarray(rows,dtype=np.float64),np.asarray(b,dtype=np.float64))
    return tuple(float(i) for i in h)


def _composite_quad(dst: Image.Image, image: Image.Image,
                    vertices: list[tuple[float, float, float]], cam: Camera,
                    size: tuple[int,int], occupancy: dict | None = None,
                    label: str | None = None) -> None:
    screen = [_project(v,cam,size) for v in vertices]
    if any(p is None for p in screen):
        # A fixed card crossed the camera's near plane: never render behind it.
        return
    coords = [p for p in screen if p is not None]
    minx = max(0, int(math.floor(min(x for x,_ in coords))))
    miny = max(0, int(math.floor(min(y for _,y in coords))))
    maxx = min(size[0], int(math.ceil(max(x for x,_ in coords))))
    maxy = min(size[1], int(math.ceil(max(y for _,y in coords))))
    if maxx <= minx or maxy <= miny:
        return
    local = [(x-minx,y-miny) for x,y in coords]
    iw,ih=image.size
    source = [(0.,0.),(float(iw),0.),(float(iw),float(ih)),(0.,float(ih))]
    try:
        coeff = _homography(local,source)
        warped = image.transform((maxx-minx,maxy-miny),Image.Transform.PERSPECTIVE,
                                 coeff,resample=Image.Resampling.BILINEAR,
                                 fillcolor=(0,0,0,0))
    except (np.linalg.LinAlgError,ValueError,OverflowError):
        return
    if occupancy is not None and label is not None:
        a=np.asarray(warped.getchannel("A"))
        opaque=float(np.count_nonzero(a>=128))/(size[0]*size[1])
        occupancy[label]=max(occupancy.get(label,0),round(opaque,5))
    dst.alpha_composite(warped,(minx,miny))


def _vertical(p: Prop) -> list[tuple[float,float,float]]:
    return [(p.x-p.width/2,p.y+p.height/2,p.z),
            (p.x+p.width/2,p.y+p.height/2,p.z),
            (p.x+p.width/2,p.y-p.height/2,p.z),
            (p.x-p.width/2,p.y-p.height/2,p.z)]


def _sky_quad() -> list[tuple[float,float,float]]:
    width=REF_W*SKY_Z/FOCAL_REF
    height=REF_H*SKY_Z/FOCAL_REF
    return [(-width/2,height/2,SKY_Z),(width/2,height/2,SKY_Z),
            (width/2,-height/2,SKY_Z),(-width/2,-height/2,SKY_Z)]


def _floor_quad(ref_image: Image.Image) -> tuple[list[tuple[float,float,float]],Image.Image]:
    # Preserve source frame 0 exactly where physically forward-facing floor
    # rays exist, while giving every pixel a persistent world-ground position.
    top = int(REF_H/2) + 5
    image = ref_image.crop((0,top,REF_W,REF_H))
    return ([_reference_floor(0,top),
             _reference_floor(REF_W,top),
             _reference_floor(REF_W,REF_H),
             _reference_floor(0,REF_H)],image)


def frame(world: World, t: float, size: tuple[int,int] = (W,H),
          report: dict | None = None) -> Image.Image:
    cam=camera_at(t)
    out=Image.new("RGBA",size,(0,0,0,0))
    _composite_quad(out,world.sky,_sky_quad(),cam,size)
    # 38Z mountain is behind the static horizontal ground/foreground.
    far=[p for p in world.props if p.z >= 26]
    near=[p for p in world.props if p.z < 26]
    for p in far:
        _composite_quad(out,p.rgba,_vertical(p),cam,size,report,p.id)
    floor_vertices,ground=_floor_quad(world.ground)
    _composite_quad(out,ground,floor_vertices,cam,size,report,"fixed_ground")
    for p in near:
        _composite_quad(out,p.rgba,_vertical(p),cam,size,report,p.id)
    # Background comes only from owner's authored sky (not a generated matte).
    if out.getextrema()[3][0] < 255:
        # Extremely small gap at clipped infinity card edges: extend the same
        # original sky edge color, never invent new scenery.
        opaque_sky=world.sky.resize(size,Image.Resampling.BILINEAR)
        opaque_sky.alpha_composite(out)
        out=opaque_sky
    return out.convert("RGB")


def _immutable_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() or path.is_symlink():
        if path.is_file() and hashlib.sha256(path.read_bytes()).digest()==hashlib.sha256(content).digest():
            return
        raise FileExistsError("Refusing to overwrite existing owner artifact: "+str(path))
    with path.open("xb") as file:
        file.write(content)


def render(root: Path) -> dict:
    root=root.resolve()
    out=root/"videos"/NAME
    receipt=out.with_suffix(".json")
    preview=root/PREVIEW_REL
    if out.exists() or receipt.exists():
        raise FileExistsError("Immutable forest camera-only video already exists")
    world=load_world(root)
    out.parent.mkdir(parents=True,exist_ok=True)
    preview.mkdir(parents=True,exist_ok=True)
    scenes=[]
    # Windows-host previews before media encode; immutable SHA manifests.
    for t in PREVIEW_T:
        occ={}
        still=frame(world,t,report=occ)
        im=io.BytesIO();still.save(im,format="PNG",optimize=True)
        p=preview/f"forest-camera-only-png-v1-t{t:.2f}.png"
        _immutable_write(p,im.getvalue())
        scenes.append({"timeSeconds":t,"name":p.name,
                       "sha256":hashlib.sha256(im.getvalue()).hexdigest(),
                       "maxSingleCutoutCoverage":max(occ.values(),default=0.0),
                       "occupancy":occ})
    with tempfile.TemporaryDirectory(prefix=".forest-cam-v1-",dir=out.parent) as td:
        tmp=Path(td)/NAME
        cmd=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
             "-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}",
             "-framerate",str(FPS),"-i","pipe:0","-an",
             "-c:v","libx264","-preset","veryfast","-crf","18",
             "-pix_fmt","yuv420p","-movflags","+faststart",str(tmp)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for i in range(round(FPS*SECONDS)):
                assert proc.stdin is not None
                proc.stdin.write(frame(world,i/FPS).tobytes())
            proc.stdin.close();proc.stdin=None
            _,err=proc.communicate(timeout=180)
            if proc.returncode:
                raise RuntimeError("Windows forest FFmpeg failed: "+err.decode(errors="replace")[-800:])
        except Exception:
            if proc.poll() is None:proc.kill()
            proc.communicate()
            raise
        probe=subprocess.run(["ffprobe","-v","error","-show_entries",
            "stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration",
            "-of","json",str(tmp)],capture_output=True,text=True,check=True,timeout=35)
        metadata=json.loads(probe.stdout)
        stream=metadata["streams"][0]
        if (stream["codec_name"],stream["width"],stream["height"],
            stream["r_frame_rate"])!=("h264",W,H,f"{FPS}/1"):
            raise RuntimeError("Unexpected forest camera-only MP4 stream")
        if abs(float(metadata["format"]["duration"])-SECONDS)>.05:
            raise RuntimeError("Forest camera-only video duration wrong")
        # World object/file hashes have not changed during all frame renders.
        if world.world_fingerprint != load_world(root).world_fingerprint:
            raise RuntimeError("Static world transformed/modified during render")
        receipt_data={"schema":FORMAT,"status":"RENDERED_FOR_OWNER_REVIEW",
          "relativePath":str(out.relative_to(root)).replace("\\","/"),
          "videoSHA256":sha(tmp),"bytes":tmp.stat().st_size,
          "durationSeconds":SECONDS,"fps":FPS,"width":W,"height":H,
          "frames":round(FPS*SECONDS),"worldProps":len(world.props),
          "cameraOnly":True,"worldImmutable":True,"horizontalMeadow":True,
          "skySourceOnly":True,"sourcePNGCount":len(world.source_sha256),
          "openingLayoutSHA256":world.layout_sha256,
          "sourceSHA256":world.source_sha256,
          "worldFingerprint":world.world_fingerprint,
          "worldCameraPath":[{"t":round(i*SECONDS/30,4),
                            **vars(camera_at(i*SECONDS/30))} for i in range(31)],
          "previewRelativeFolder":str(PREVIEW_REL).replace("\\","/"),
          "sampledPreviewFrames":scenes,
          "passedThroughForegroundDepths":[2.6,2.7,3.4],
          "boyLegGapCrossed":False,"mountainOverflight":False,
          "artisticApproved":False,"youtubePublished":False}
        payload=(json.dumps(receipt_data,indent=2)+"\n").encode("utf8")
        _immutable_write(receipt,payload)
        os.replace(tmp,out)
    return {"status":"READY","relativePath":receipt_data["relativePath"],
           "videoSHA256":receipt_data["videoSHA256"],"bytes":receipt_data["bytes"],
           "durationSeconds":SECONDS,"fps":FPS,"width":W,"height":H,
           "cameraOnly":True,"worldImmutable":True,"horizontalMeadow":True,
           "sourcePNGCount":9,"worldProps":10,
           "previewRelativeFolder":receipt_data["previewRelativeFolder"],
           "artisticApproved":False,"youtubePublished":False}


@router.post("/api/v1/media/multiplane-depth-travel/forest-approach-b-camera-v1/render")
def render_route():
    try:
        return render(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409,detail=str(e)) from e
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as e:
        raise HTTPException(status_code=400,detail=str(e)) from e
