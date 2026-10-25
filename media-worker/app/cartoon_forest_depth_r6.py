"""Forest r6: numbered-word-approved immutable RGBA planes and one drone camera.

All sprites and landscape pieces are baked ONCE into fixed depth planes. Every
frame then uses the word r4/r5 inverse-affine camera warp, not per-prop resize,
round, bob, sprite relocation, per-scene easing, alpha fading or sprite motion.
Rendering/MP4 delivery: the owner's Windows media worker ONLY.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw, ImageFilter

from .cartoon_forest_multilevel import ATLAS_SHA, BUNDLED, load_assets, register_assets, sha
from .cartoon_forest_depth_r5 import stage, mountains
from .word_multiplane import _r4_hermite_camera_xy

router = APIRouter()
FORMAT = "CARTOON_FOREST_FIXED_WORD_CAMERA_R6"
NAME = "cartoon-forest-word-camera-static-props-windows-r6.mp4"
W, H, FPS, SECONDS = 1280, 720, 24, 10.0
PLANE_SIZE = (1920, 1080)
SOURCE_CENTER = (PLANE_SIZE[0] / 2, PLANE_SIZE[1] / 2)
FRAME_CENTER = (W / 2, H / 2)
PIXELS_PER_WORLD = 105.0
GROUND_Y = 727.0
FOCAL_Z = 5.5
END_Z = 19.10
GATE_Z = 12.60
# Fixed Z coordinates. One still layer may contain several rooted forest props.
DEPTHS = (4.20, 6.85, 9.15, GATE_Z, 17.75, 21.90, 26.20, 32.0)
# These are camera path points, NOT offsets to any layer or any object.
# Pixel X only; keep Y constant so there can be no invented up-down bounce.
XY_WAYPOINTS = (
    (0., 0.), (12., 0.), (24., 0.), (-9., 0.),
    (8., 0.), (17., 0.), (0., 0.),
)


@dataclass(frozen=True)
class Camera:
    x: float
    y: float
    z: float


@dataclass(frozen=True)
class FixedPlane:
    name: str
    z: float
    scene: str
    source_ids: tuple[str, ...]
    rgba: Image.Image


def camera(t: float) -> Camera:
    """The SAME global Z exponent and C1 Hermite XY as accepted word r4/r5."""
    u = max(0.0, min(1.0, t / SECONDS))
    z = END_Z * (1.0 - (1.0-u)**1.6)
    # Word r4/r5 shared Hermite spline, evaluated against depth milestones.
    phase = min(6.0, 6.0 * z / END_Z)
    x, y = _r4_hermite_camera_xy(phase, XY_WAYPOINTS)
    return Camera(x, y, z)


def _plane_for(z: float) -> int:
    return min(range(len(DEPTHS)), key=lambda i: abs(DEPTHS[i]-z))


def _draw_prop_baked(canvas: Image.Image, o, images: dict[str, Image.Image]) -> None:
    """One-time native subimage placement. NEVER called inside the frame loop."""
    img = images[o.asset]
    height = max(8, int(round(o.height * 76)))
    width = max(8, round(height * img.width / img.height))
    art = img.resize((width, height), Image.Resampling.LANCZOS)
    if o.flip:
        art = art.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    x = round(SOURCE_CENTER[0] + o.x * PIXELS_PER_WORLD - width/2)
    y = round(GROUND_Y - o.y * PIXELS_PER_WORLD - height)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(PLANE_SIZE[0], x+width), min(PLANE_SIZE[1], y+height)
    if x1 > x0 and y1 > y0:
        region = art.crop((x0-x, y0-y, x1-x, y1-y))
        canvas.alpha_composite(region, (x0, y0))


def _draw_mountain_baked(canvas: Image.Image, shape) -> None:
    """Illustrated ridge vertices fixed once; zero frame-time geometry changes."""
    verts = [(round(SOURCE_CENTER[0] + x*PIXELS_PER_WORLD),
              round(GROUND_Y-y*76)) for x, y in shape.vertices]
    d = ImageDraw.Draw(canvas)
    d.polygon(verts, fill=tuple(shape.fill)+(255,))
    d.line(verts, fill=(80, 98, 77, 255), width=3, joint="curve")


def _draw_soil_baked(canvas: Image.Image, objects: list) -> None:
    """Optional individual world-fixed small planted base patches under roots."""
    d = ImageDraw.Draw(canvas)
    for o in objects:
        if o.asset == "hills":
            continue
        x = round(SOURCE_CENTER[0] + o.x * PIXELS_PER_WORLD)
        y = round(GROUND_Y - o.y * PIXELS_PER_WORLD)
        width = min(75, max(14, round(o.height*10)))
        d.ellipse((x-width, y-5, x+width, y+5), fill=(145, 162, 128, 255))


def compile_fixed_world(images: dict[str, Image.Image]) -> tuple[FixedPlane, ...]:
    """Freeze the entire authored world before computing even a single frame.

    All objects on a depth layer receive the exact same continuous affine camera
    transformation. No individual screen-space coordinates are computed at t>0.
    """
    groups = [[] for _ in DEPTHS]
    ridge_groups = [[] for _ in DEPTHS]
    for obj in stage():
        groups[_plane_for(obj.z)].append(obj)
    for ridge in mountains():
        ridge_groups[_plane_for(ridge.z)].append(ridge)
    planes = []
    for i, z in enumerate(DEPTHS):
        img = Image.new("RGBA", PLANE_SIZE, (0,0,0,0))
        # Terrain behind planted props inside the SAME immutable depth plane.
        for ridge in ridge_groups[i]:
            _draw_mountain_baked(img, ridge)
        _draw_soil_baked(img, groups[i])
        for obj in groups[i]:
            _draw_prop_baked(img, obj, images)
        ids = tuple([r.id for r in ridge_groups[i]] +
                    [o.id for o in groups[i]])
        scene = "scene2" if z > GATE_Z+.01 else "scene1"
        planes.append(FixedPlane(f"forest-fixed-depth-{i+1}", z, scene, ids, img))
    return tuple(planes)


def warp_fixed_plane(plane: Image.Image, cam: Camera, depth_z: float) -> Image.Image | None:
    """Approved word_multiplane._r3_warp affine equation on 16:9 overscan RGBA.

    Inverse map maps output pixel to the unchanged original source image:
      sourceX = x / scale + CsrcX - CviewX/scale + cameraX
    and similarly for Y. This uses subpixel bicubic resampling of a frozen plane.
    """
    distance = depth_z-cam.z
    if distance <= 0:
        return None
    scale = FOCAL_Z / distance
    if scale < .055:
        return None
    inv = 1.0 / scale
    return plane.transform(
        (W,H), Image.Transform.AFFINE,
        (inv, 0., SOURCE_CENTER[0] - FRAME_CENTER[0]*inv + cam.x,
         0., inv, SOURCE_CENTER[1] - FRAME_CENTER[1]*inv + cam.y),
        resample=Image.Resampling.BICUBIC,
        fillcolor=(0,0,0,0),
    )


def _background() -> Image.Image:
    """Only infinitely distant sky/grass matte; not animated props or path."""
    img = Image.new("RGBA", (W,H), (197,220,216,255))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y/H
        d.line((0,y,W,y), fill=(round(190+30*k),round(218+5*k),
                               round(228-49*k),255))
    d.ellipse((1010,67,1090,147),fill=(254,235,191,255))
    for x,y,s in ((142,126,1.),(530,100,.8),(1100,181,.65)):
        d.ellipse((x,y+15*s,x+96*s,y+42*s),fill=(246,238,221,255))
        d.ellipse((x+22*s,y,x+105*s,y+49*s),fill=(246,238,221,255))
        d.ellipse((x+68*s,y+12*s,x+147*s,y+48*s),fill=(246,238,221,255))
    # Untextured distant field avoids screen-space 'bouncing' grass tufts.
    d.polygon([(0,508),(160,493),(430,516),(720,490),(980,510),
               (1280,494),(1280,H),(0,H)],fill=(183,199,151,255))
    d.polygon([(0,599),(190,587),(425,600),(820,591),(1280,599),
               (1280,H),(0,H)],fill=(195,202,153,255))
    return img


def verify_aperture(planes: tuple[FixedPlane,...]) -> list[dict]:
    """Same r5 real-alpha clearance principle, no object moved to make a gap."""
    records = []
    cam_at_gate = camera(SECONDS*.52)
    for i, plane in enumerate(planes[:5]):
        # Evaluate physical layer XY directly at camera's nearest possible crossing.
        crossed = abs(cam_at_gate.z-plane.z)<4.0
        x = round(SOURCE_CENTER[0] + cam_at_gate.x)
        y = round(SOURCE_CENTER[1] + cam_at_gate.y)
        alpha = plane.rgba.getchannel("A")
        area = alpha.crop((x-10,y-10,x+11,y+11))
        peak = area.getextrema()[1]
        records.append({"plane":plane.name,"z":plane.z,
                        "crossingNearGate":crossed,"clearanceMaxAlpha":peak})
        if peak > 100:
            raise ValueError("Fixed forest layer blocks chosen camera opening: "+plane.name)
    return records


def draw_frame(t: float, planes: tuple[FixedPlane, ...], bg: Image.Image) -> Image.Image:
    c = camera(t)
    image = bg.copy()
    for layer in reversed(planes):
        projected = warp_fixed_plane(layer.rgba, c, layer.z)
        if projected is not None:
            image.alpha_composite(projected)
    return image.convert("RGB")


def validate_world(planes: tuple[FixedPlane, ...]) -> dict:
    if len(planes) != len(DEPTHS):
        raise ValueError("Missing frozen world depth layer")
    assert tuple(p.z for p in planes) == DEPTHS
    if any(p.rgba.mode!="RGBA" or p.rgba.size!=PLANE_SIZE for p in planes):
        raise ValueError("All scene layers must be fixed overscan RGBA images")
    pts = [camera(SECONDS*i/500) for i in range(501)]
    if not all(a.z < b.z for a,b in zip(pts,pts[1:])):
        raise ValueError("Global camera must move forward throughout")
    if not (camera(0).z < GATE_Z < camera(SECONDS).z):
        raise ValueError("Camera does not cross landscape opening")
    if any(abs(p.y) > 1e-9 for p in pts):
        raise ValueError("Unexpected camera Y motion — no bounce permitted")
    if any(abs(p.x)>75 for p in pts):
        raise ValueError("Camera left authored clear corridor")
    return {"planeCount":len(planes),
            "planeSHA256":[hashlib.sha256(p.rgba.tobytes()).hexdigest() for p in planes],
            "clearance":verify_aperture(planes)}


def render(media_root: Path) -> dict:
    root = media_root.resolve()
    videos, scenes = root/"videos", root/"scene-plans"
    videos.mkdir(parents=True,exist_ok=True)
    scenes.mkdir(parents=True,exist_ok=True)
    output = videos/NAME
    scene = scenes/NAME.replace(".mp4",".json")
    receipt = output.with_suffix(".json")
    if any(p.exists() for p in (output,scene,receipt)):
        raise FileExistsError("Immutable forest r6 video already exists")
    lock = output.with_suffix(".lock")
    fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    try:
        images = load_assets(BUNDLED)
        register_assets(root,images)
        planes = compile_fixed_world(images)
        validation = validate_world(planes)
        bg = _background()
        manifest = {"format":FORMAT,"category":"MULTILEVEL_MULTILAYER_VIDEO",
                    "ownerGoal":"STATIC_PROPS_SINGLE_MOVING_WORD_R5_CAMERA",
                    "reference":"media-worker/app/word_multiplane.py::_r3_warp,_r4_path,_r4_hermite_camera_xy",
                    "projection":"FIXED_OVERSCAN_RGBA_LAYER_INV_AFFINE_SUBPIXEL_BICUBIC",
                    "allPropsPrebaked":True,"perObjectFrameUpdates":False,
                    "cameraYFixed":True,"cameraFocal":FOCAL_Z,
                    "worldStage":[asdict(p) for p in stage()],
                    "landforms":[asdict(r) for r in mountains()],
                    "staticPlanes":[{"id":p.name,"z":p.z,"scene":p.scene,
                                     "contents":list(p.source_ids),
                                     "sourceSha256":validation["planeSHA256"][i]}
                                    for i,p in enumerate(planes)],
                    "cameraPath":[{"t":round(i*SECONDS/20,3),
                                   **asdict(camera(i*SECONDS/20))}
                                  for i in range(21)],
                    "alphaClearance":validation["clearance"],
                    "sourceAtlasSHA256":ATLAS_SHA,
                    "outputName":NAME,"width":W,"height":H,"fps":FPS,
                    "durationSeconds":SECONDS}
        with tempfile.TemporaryDirectory(prefix=".forest-word-r6-",dir=videos) as tmp:
            td = Path(tmp)
            temp = td/NAME
            cmd = ["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
                   "-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}",
                   "-framerate",str(FPS),"-i","pipe:0","-an","-c:v","libx264",
                   "-preset","veryfast","-crf","18","-pix_fmt","yuv420p",
                   "-movflags","+faststart",str(temp)]
            proc = subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            try:
                for n in range(round(SECONDS*FPS)):
                    assert proc.stdin is not None
                    proc.stdin.write(draw_frame(n/FPS,planes,bg).tobytes())
                proc.stdin.close()
                proc.stdin = None
                _, err = proc.communicate(timeout=240)
                if proc.returncode:
                    raise RuntimeError("FFmpeg error: "+err.decode(errors="replace")[-850:])
            except Exception:
                if proc.poll() is None:
                    proc.kill()
                proc.communicate()
                raise
            # Immutable source layers did not change while frames were projected.
            end_hash = [hashlib.sha256(p.rgba.tobytes()).hexdigest() for p in planes]
            if end_hash != validation["planeSHA256"]:
                raise RuntimeError("Fixed plane image mutated during camera render")
            probe=subprocess.run(["ffprobe","-v","error","-show_entries",
                "stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size",
                "-of","json",str(temp)],capture_output=True,text=True,check=True,timeout=35)
            info=json.loads(probe.stdout)
            vid=info["streams"][0]
            if (vid["codec_name"],vid["width"],vid["height"],vid["r_frame_rate"]) != ("h264",W,H,"24/1") or abs(float(info["format"]["duration"])-SECONDS)>.06:
                raise RuntimeError("Host-rendered forest r6 ffprobe mismatch")
            s_tmp=td/"scene.json"
            s_tmp.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
            result={"format":FORMAT,"relativePath":str(output.relative_to(root)).replace("\\","/"),
                    "sceneRelativePath":str(scene.relative_to(root)).replace("\\","/"),
                    "videoSHA256":sha(temp),"bytes":temp.stat().st_size,
                    "width":W,"height":H,"fps":FPS,"durationSeconds":SECONDS,
                    "frames":int(FPS*SECONDS),"planeCount":len(planes),
                    "sourceAtlasSHA256":ATLAS_SHA,"staticPlaneHashesVerified":True,
                    "cameraOnly":True,"monotonicForwardZ":True,
                    "noCameraYBob":True,"originalWordR5ProjectionReused":True,
                    "youtubePublished":False}
            r_tmp=td/"receipt.json"
            r_tmp.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
            os.replace(temp,output)
            os.replace(s_tmp,scene)
            os.replace(r_tmp,receipt)
            return result
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/cartoon-forest-word-camera-r6/render")
def render_route():
    try:
        return render(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as exc:
        raise HTTPException(status_code=409,detail=str(exc)) from exc
    except (RuntimeError,ValueError,OSError,subprocess.CalledProcessError) as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc
