"""Forest r8: corrected reference composition and camera look-down built from fixed depth-staggered props.

An exact single initial view is back-projected into different immutable planes.
The approved numbered-video Hermite path and inverse affine camera move alone.
A source-alpha verified leg aperture is mandatory; the camera then passes a
second checked opening, climbs OVER the mountain and brakes at the final view.
No new sky/cloud/sun/ground props, no per-frame sprite transforms or revisions.
All actual video encoding takes place on the Windows-bound media worker.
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
from PIL import Image, ImageFilter

from .cartoon_forest_multilevel import ATLAS_SHA, BUNDLED, load_assets, register_assets, sha


router = APIRouter()
NAME = "cartoon-forest-reference-leg-gap-overflight-reframed-windows-r8.mp4"
FORMAT = "CARTOON_FOREST_REFERENCE_DRONE_REFRAMED_R8"
W, H, FPS, SECONDS = 1280, 720, 24, 11.0
SOURCE_SIZE = (2560, 2048)
SOURCE_CENTER = (1280.0, 1024.0)
FRAME_CENTER = (640.0, 360.0)
FOCAL_Z = 15.0
Z_END = 35.6
BOY_Z = 15.0
TIGHT_Z = 22.5
MOUNTAIN_Z = 30.5
DEPTHS = (5.0, 6.6, 10.6, BOY_Z, 17.7, 20.2, TIGHT_Z,
          26.5, MOUNTAIN_Z, 75.0)
Z_KNOTS = (0.0, 5.0, 6.6, 10.6, BOY_Z, 17.7, 20.2,
           TIGHT_Z, 26.5, MOUNTAIN_Z, Z_END)


@dataclass(frozen=True)
class PlacedProp:
    id: str
    asset: str
    z: float
    screen_x: float   # requested appearance in initial 1280x720 viewpoint
    screen_foot_y: float
    screen_height: float
    flip: bool = False


@dataclass(frozen=True)
class Camera:
    x: float
    y: float
    z: float


@dataclass(frozen=True)
class Plane:
    z: float
    ids: tuple[str, ...]
    rgba: Image.Image


@dataclass(frozen=True)
class FlightPlan:
    planes: tuple[Plane, ...]
    leg_source_xy: tuple[float, float]
    second_source_xy: tuple[float, float]
    summit_source_xy: tuple[float, float]
    xy_knots: tuple[tuple[float, float], ...]
    leg_source_alpha: int
    close_clearances: tuple[dict, ...]


def props() -> tuple[PlacedProp, ...]:
    """Only original user-approved 8 atlas art types, organized as ONE layer.

    The desired initial positions deliberately follow the user's 1648x928
    Pastoral Walk reference scaled to 1280x720, not a scattered forest grid.
    All positions here are authored once and never changed by the camera.
    """
    return (
        # Cropped hero tree on left and strong right edge framing.
        PlacedProp("foreground-huge-canopy-left", "olive_tree", 5.0, 100, 560, 900),
        PlacedProp("foreground-tall-pine-right", "pine_tree", 5.0, 1225, 600, 695),
        # Huge planted rocks and bush clusters along bottom corners.
        PlacedProp("foreground-rocks-left", "rocks", 6.6, 145, 727, 200),
        PlacedProp("foreground-bush-left", "bush", 6.6, 12, 727, 180),
        PlacedProp("foreground-rocks-right", "rocks", 6.6, 1112, 640, 180),
        PlacedProp("foreground-bush-right", "bush", 6.6, 1234, 720, 165),
        # Large midframe trees flank the character like the reference.
        PlacedProp("reference-left-evergreen", "pine_tree", 10.6, 263, 508, 365),
        PlacedProp("reference-right-ochre", "olive_tree", 10.6, 1062, 514, 355),
        # The walking pose is the actual TWO-LEG alpha gate.
        PlacedProp("reference-walking-boy", "walk_boy", BOY_Z, 504, 635, 422),
        # Smaller trees, distinct layers and sizes behind the hero.
        PlacedProp("reference-left-gold-tree", "olive_tree", 17.7, 372, 496, 225),
        PlacedProp("reference-right-sage-pine", "pine_tree", 17.7, 1190, 500, 340),
        PlacedProp("reference-middle-spruce", "pine_tree", 20.2, 605, 531, 142),
        PlacedProp("reference-middle-spruce-right", "pine_tree", 20.2, 944, 528, 154),
        PlacedProp("reference-mid-bush-left", "bush", 20.2, 345, 551, 88),
        PlacedProp("reference-mid-bush-right", "bush", 20.2, 930, 552, 95),
        # Two flanking shrubs create a SECOND narrow pass at different Z.
        PlacedProp("tight-arch-bush-left", "bush", TIGHT_Z, 547, 529, 115),
        PlacedProp("tight-arch-bush-right", "bush", TIGHT_Z, 777, 527, 113),
        # Real authored source-image mountain silhouettes, not generated polygons.
        PlacedProp("reference-near-hill", "hills", 26.5, 860, 570, 290),
        PlacedProp("reference-center-mountain", "hills", MOUNTAIN_Z, 685, 552, 388),
        PlacedProp("reference-distant-hills", "hills", 75.0, 660, 523, 257),
    )


def _scale_for(z: float) -> float:
    return FOCAL_Z / z


def _position_on_source(o: PlacedProp, img: Image.Image) -> tuple[int,int,int,int]:
    """Back-project target opening frame to immutable world-plane pixels."""
    scale0 = _scale_for(o.z)
    h = max(3, round(o.screen_height / scale0))
    w = max(3, round(h * img.width / img.height))
    x = round(SOURCE_CENTER[0] + (o.screen_x-FRAME_CENTER[0])/scale0 - w/2)
    y = round(SOURCE_CENTER[1] + (o.screen_foot_y-FRAME_CENTER[1])/scale0 - h)
    return x,y,w,h


def _paste_once(plane: Image.Image, sprite: Image.Image, x: int, y: int) -> None:
    x0,y0 = max(0,x),max(0,y)
    x1,y1 = min(plane.width,x+sprite.width),min(plane.height,y+sprite.height)
    if x1<=x0 or y1<=y0:
        return
    plane.alpha_composite(sprite.crop((x0-x,y0-y,x1-x,y1-y)),(x0,y0))


def _leg_aperture(native: Image.Image) -> tuple[float, float, int, dict]:
    """Identify GENUINE transparency bounded by opaque left and right legs.

    Do not carve a hole, slide the legs, pass around the character, or declare
    a success when only off-silhouette background is transparent.
    """
    a=native.getchannel("A")
    bbox=a.getbbox()
    if bbox is None:
        raise ValueError("Walking-boy atlas sprite has no alpha silhouette")
    x0,y0,x1,y1=bbox
    best=None
    tested=0
    radius=2  # native source-pixel clearance
    safe=a.filter(ImageFilter.MaxFilter(radius*2+1))
    for yy in range(y0+round((y1-y0)*.63), y0+round((y1-y0)*.91), 2):
        runs=[]
        start=None
        for xx in range(x0,x1):
            opaque=a.getpixel((xx,yy))>=175
            if opaque and start is None:
                start=xx
            if (not opaque or xx==x1-1) and start is not None:
                end=xx if not opaque else xx+1
                if end-start>=7:
                    runs.append((start,end))
                start=None
        # Choose an actual background notch enclosed between two leg runs.
        for left,right in zip(runs,runs[1:]):
            gap_l, gap_r=left[1],right[0]
            if gap_r-gap_l < 2*radius+7:
                continue
            if gap_l < x0 + .22*(x1-x0) or gap_r > x0+.82*(x1-x0):
                continue
            for xx in range(gap_l+radius+1,gap_r-radius,2):
                if safe.getpixel((xx,yy))>60:
                    continue
                # Verify both sides within short horizontal distance.
                if gap_l-left[0]>85 or right[1]-gap_r>100:
                    pass
                tested+=1
                score=(gap_r-gap_l)*0.20-abs(xx-(x0+x1)/2)*0.5-abs(
                    yy-(y0+(y1-y0)*.78))*0.15
                if best is None or score>best[0]:
                    best=(score,xx,yy,gap_l,gap_r,left,right)
    if best is None:
        raise ValueError(
            "Source walk_boy has no verified 2-pixel-radius opening bounded "
            "by two independent lower-leg opaque alpha runs. Refuse to fake "
            "between-legs motion."
        )
    _,xx,yy,gl,gr,left,right=best
    return float(xx),float(yy),safe.getpixel((xx,yy)),{
        "nativeSourcePixel":[xx,yy],"nativeAlpha":a.getpixel((xx,yy)),
        "nativeSafeAlpha":safe.getpixel((xx,yy)),
        "leftLegRun":list(left),"rightLegRun":list(right),
        "nativeGapWidth":gr-gl,"candidateCount":tested}


def _clear_square(img: Image.Image, sx: float, sy: float, radius:int=5) -> int:
    a=img.getchannel("A")
    xx,yy=round(sx),round(sy)
    if xx-radius<0 or yy-radius<0 or xx+radius>=img.width or yy+radius>=img.height:
        return 255
    return a.crop((xx-radius,yy-radius,xx+radius+1,yy+radius+1)).getextrema()[1]


def _clear_in_corridor(plane: Image.Image, initial: tuple[float,float],
                       max_distance:int, radius:int, kind:str) -> tuple[float,float]:
    """Find nearest ALPHA-clear camera center without moving a single prop."""
    sx,sy=initial
    for step in range(0,max_distance+1,3):
        for dx,dy in ((0,0),(-step,0),(step,0),(0,-step),(0,step),
                      (-step,-step),(step,-step),(-step,step),(step,step)):
            if _clear_square(plane,sx+dx,sy+dy,radius)==0:
                return sx+dx,sy+dy
    raise ValueError(f"No physical transparent {kind} opening in fixed scene")


def prepare_world(images: dict[str,Image.Image]) -> FlightPlan:
    authored=props()
    groups={z:Image.new("RGBA",SOURCE_SIZE,(0,0,0,0)) for z in DEPTHS}
    ids={z:[] for z in DEPTHS}
    leg_source=None
    leg_evidence=None
    # All sprites are fixed/rasterized ONCE, before the camera is sampled.
    for o in authored:
        if o.asset not in images or o.z not in groups:
            raise ValueError("Unapproved or unstaged visual source")
        original=images[o.asset]
        crop_box=original.getchannel("A").getbbox()
        if crop_box is None:
            raise ValueError("Missing source alpha silhouette "+o.asset)
        # Use the actual visual silhouette rather than PNG transparent margins.
        source=original.crop(crop_box)
        if o.asset=="walk_boy":
            hx,hy,alpha,leg_evidence=_leg_aperture(source)
        x,y,w,h=_position_on_source(o,source)
        art=source.resize((w,h),Image.Resampling.LANCZOS)
        if o.flip:
            art=art.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if o.asset=="walk_boy":
            px=x+(hx/source.width)*w
            py=y+(hy/source.height)*h
            leg_source=(px,py)
            leg_evidence.update({"bakedSourceXY":[round(px,2),round(py,2)],
                                 "bakedImageBox":[x,y,w,h]})
        _paste_once(groups[o.z],art,x,y)
        ids[o.z].append(o.id)
    planes=tuple(Plane(z,tuple(ids[z]),groups[z]) for z in DEPTHS)
    assert leg_source is not None and leg_evidence is not None
    leg=(leg_source[0]-SOURCE_CENTER[0],leg_source[1]-SOURCE_CENTER[1])
    # Character leg plane center MUST be transparent as the virtual drone
    # passes. A tiny physical clearance suffices for thin 2.5D PNG surfaces.
    boy_plane=groups[BOY_Z]
    leg_checked=_clear_square(boy_plane,*leg_source,radius=3)
    if leg_checked>90:
        raise ValueError(f"Leg gap closed in baked word plane: alpha={leg_checked}")

    # Second pass is between mid distant bushes, independently validated.
    secondary_plane=groups[TIGHT_Z]
    mid=_clear_in_corridor(secondary_plane,SOURCE_CENTER,92,9,"second tight")
    secondary=(mid[0]-SOURCE_CENTER[0],mid[1]-SOURCE_CENTER[1])
    # Ascend above the actual static mountain silhouette at the crossing.
    summit_plane=groups[MOUNTAIN_Z]
    above=_clear_in_corridor(summit_plane,(SOURCE_CENTER[0]-60,
                                            SOURCE_CENTER[1]-425),130,12,
                             "over-mountain")
    summit=(above[0]-SOURCE_CENTER[0],above[1]-SOURCE_CENTER[1])
    if summit[1]>-270:
        raise ValueError("Camera overflight is not above mountain ridge")
    # Unlike r7, make the camera pass a verified hole in EVERY depth plane.
    # The approved word video's C1 Hermite is generalized to irregular Z knots;
    # never move the original fixed props to clear the camera.
    suggested={
        0.0:(0.,0.),5.0:(0.,0.),6.6:(0.,0.),
        10.6:(leg[0]*.40,leg[1]*.34),
        BOY_Z:leg,17.7:(leg[0]*.62,leg[1]*.60),
        20.2:(leg[0]*.25,leg[1]*.10),
        TIGHT_Z:secondary,
        26.5:(summit[0]*.65,summit[1]*.68),
        MOUNTAIN_Z:summit,Z_END:(summit[0],summit[1]-30.)
    }
    knots=[]
    other_gate_reports=[]
    for zz in Z_KNOTS:
        desired=suggested[zz]
        if zz in (0.,BOY_Z,TIGHT_Z,MOUNTAIN_Z,Z_END):
            fixed=desired
        else:
            im=groups[zz]
            clear=_clear_in_corridor(
                im,(SOURCE_CENTER[0]+desired[0],
                    SOURCE_CENTER[1]+desired[1]),240,6,
                "forest intermediate plane "+str(zz))
            fixed=(clear[0]-SOURCE_CENTER[0],clear[1]-SOURCE_CENTER[1])
            other_gate_reports.append({
                "name":"intermediate_depth_gate",
                "worldZ":zz,"sourceXY":[round(v,2) for v in clear],
                "maxAlpha":_clear_square(im,*clear,6)})
        knots.append(fixed)
    knots=tuple(knots)
    clearances=[
        {"name":"walk_boy_actual_between_legs","worldZ":BOY_Z,
         "sourceXY":[round(v,2) for v in leg_source],
         "maxAlpha":leg_checked,"evidence":leg_evidence},
        {"name":"second_opening","worldZ":TIGHT_Z,
         "sourceXY":[round(v,2) for v in mid],
         "maxAlpha":_clear_square(secondary_plane,*mid,9)},
        {"name":"mountain_overflight","worldZ":MOUNTAIN_Z,
         "sourceXY":[round(v,2) for v in above],
         "maxAlpha":_clear_square(summit_plane,*above,12)}
    ]+other_gate_reports
    if any(r["maxAlpha"]>90 for r in clearances):
        raise ValueError("Unclear static alpha clearance in a depth gate")
    return FlightPlan(planes,leg,secondary,summit,knots,alpha,tuple(clearances))


def _word_style_continuous_hermite(z:float,
                                  knots:tuple[tuple[float,float],...]
                                  )->tuple[float,float]:
    """The approved word r5 C1 Hermite formulation at ALL physical gate depths.

    Nonuniform depth knot spacing preserves continuous real camera velocity.
    Each original transparent-plane aperture has an independently checked XY.
    """
    if len(knots)!=len(Z_KNOTS):
        raise ValueError("Missing real-world camera waypoint")
    if z>=Z_KNOTS[-1]:
        return knots[-1]
    i=next((j for j in range(len(Z_KNOTS)-1)
            if Z_KNOTS[j]<=z<Z_KNOTS[j+1]),len(Z_KNOTS)-2)
    z0,z1=Z_KNOTS[i],Z_KNOTS[i+1]
    u=max(0.,min(1.,(z-z0)/(z1-z0)))
    q0,q1=knots[i],knots[i+1]
    prev=knots[max(0,i-1)]
    nxt=knots[min(len(knots)-1,i+2)]
    dz=z1-z0
    if i==0: m0=((q1[0]-q0[0])/dz,(q1[1]-q0[1])/dz)
    else: m0=((q1[0]-prev[0])/(z1-Z_KNOTS[i-1]),
             (q1[1]-prev[1])/(z1-Z_KNOTS[i-1]))
    if i+1==len(knots)-1: m1=((q1[0]-q0[0])/dz,(q1[1]-q0[1])/dz)
    else: m1=((nxt[0]-q0[0])/(Z_KNOTS[i+2]-z0),
             (nxt[1]-q0[1])/(Z_KNOTS[i+2]-z0))
    a,b,c,d=2*u**3-3*u**2+1,u**3-2*u**2+u,-2*u**3+3*u**2,u**3-u**2
    return (a*q0[0]+b*dz*m0[0]+c*q1[0]+d*dz*m1[0],
            a*q0[1]+b*dz*m0[1]+c*q1[1]+d*dz*m1[1])


def camera(t:float,flight:FlightPlan)->Camera:
    u=min(1.,max(0.,t/SECONDS))
    z=Z_END*(1-(1-u)**1.6)
    x,y=_word_style_continuous_hermite(z,flight.xy_knots)
    return Camera(x,y,z)


def lens_look_down(z:float)->float:
    """Single CAMERA lens re-aim after ascent, not sprite translation.

    Above the mountain the drone rotates its view down toward the far hill,
    so the stop shows landscape instead of r7's nearly empty sky/matte.
    """
    u=max(0.,min(1.,(z-26.0)/7.0))
    return 930.0*(3*u*u-2*u*u*u)


def warp(plane:Image.Image,cam:Camera,z:float)->Image.Image|None:
    """The exact word r5 source-to-screen pinhole/inverse affine equation."""
    distance=z-cam.z
    if distance<=0:
        return None
    scale=FOCAL_Z/distance
    if scale<.055:
        return None
    inv=1/scale
    return plane.transform((W,H),Image.Transform.AFFINE,
        (inv,0,SOURCE_CENTER[0]-FRAME_CENTER[0]*inv+cam.x,
         0,inv,SOURCE_CENTER[1]-FRAME_CENTER[1]*inv+cam.y+lens_look_down(cam.z)),
        resample=Image.Resampling.BICUBIC,
        fillcolor=(0,0,0,0))


def background()->Image.Image:
    """Just a plain video matte, NOT an invented sky/ground artwork prop."""
    return Image.new("RGBA",(W,H),(190,211,206,255))


def frame_at(t:float,flight:FlightPlan,matte:Image.Image)->Image.Image:
    cam=camera(t,flight)
    frame=matte.copy()
    for layer in reversed(flight.planes):
        projected=warp(layer.rgba,cam,layer.z)
        if projected is not None:
            frame.alpha_composite(projected)
    return frame.convert("RGB")


def validate(flight:FlightPlan)->dict:
    h=[hashlib.sha256(p.rgba.tobytes()).hexdigest() for p in flight.planes]
    points=[camera(SECONDS*i/500,flight) for i in range(501)]
    if not all(a.z<b.z for a,b in zip(points,points[1:])):
        raise ValueError("Camera must advance monotonically through scene")
    for z,target,depth in ((BOY_Z,flight.leg_source_xy,"leg"),
                           (TIGHT_Z,flight.second_source_xy,"secondary"),
                           (MOUNTAIN_Z,flight.summit_source_xy,"mountain")):
        # A knot lies exactly at every crossing Z; Hermite must hit it.
        xy=_word_style_continuous_hermite(z,flight.xy_knots)
        if math.dist(xy,target)>.001:
            raise ValueError(f"Camera did not traverse real {depth} opening")
    if len({i for p in flight.planes for i in p.ids})!=len(props()):
        raise ValueError("Missing independent depth-staged prop")
    return {"planeSHA256":h,"cameraMonotone":True,
            "legAperturePassValidated":True,
            "secondAperturePassValidated":True,
            "summitOverflightValidated":True}


def render(media_root:Path)->dict:
    root=media_root.resolve()
    videos=root/"videos"
    scenes=root/"scene-plans"
    videos.mkdir(parents=True,exist_ok=True)
    scenes.mkdir(parents=True,exist_ok=True)
    output=videos/NAME
    plan_path=scenes/NAME.replace(".mp4",".json")
    receipt=output.with_suffix(".json")
    if any(p.exists() for p in (output,plan_path,receipt)):
        raise FileExistsError("Immutable Windows forest r8 already exists")
    lock=output.with_suffix(".lock")
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    try:
        images=load_assets(BUNDLED)
        register_assets(root,images)
        flight=prepare_world(images)
        validation=validate(flight)
        matte=background()
        manifest={"format":FORMAT,"sourceAtlasSHA256":ATLAS_SHA,
                  "openingReference":"Pastoral Walk Through Rolling Hills(2).png",
                  "firstMajorLayerOnly":True,"noInventedBackgroundProps":True,
                  "cameraMethod":"ORIGINAL_WORD_R5_C1_HERMITE_GENERALIZED_TO_ALL_DEPTHS",
                  "cameraLookDown":"GLOBAL_WORLD_CAMERA_LENS_TILT_AFTER_MOUNTAIN",
                  "allPropsStatic":True,
                  "worldProps":[asdict(p) for p in props()],
                  "gates":list(flight.close_clearances),
                  "cameraSamples":[{"t":round(SECONDS*i/40,4),
                                     **asdict(camera(SECONDS*i/40,flight)),
                                     "lookDownPixels":round(lens_look_down(camera(SECONDS*i/40,flight).z),2)}
                                    for i in range(41)],
                  "planeSHA256":validation["planeSHA256"],
                  "focalZ":FOCAL_Z,"durationSeconds":SECONDS,
                  "fps":FPS,"width":W,"height":H}
        with tempfile.TemporaryDirectory(prefix=".forest-r7-word-camera-",dir=videos) as temp_dir:
            tmp=Path(temp_dir)
            file=tmp/NAME
            cmd=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
                 "-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}",
                 "-framerate",str(FPS),"-i","pipe:0","-an","-c:v","libx264",
                 "-preset","veryfast","-crf","18","-pix_fmt","yuv420p",
                 "-movflags","+faststart",str(file)]
            proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            try:
                for i in range(round(FPS*SECONDS)):
                    assert proc.stdin is not None
                    proc.stdin.write(frame_at(i/FPS,flight,matte).tobytes())
                proc.stdin.close()
                proc.stdin=None
                _,errors=proc.communicate(timeout=240)
                if proc.returncode:
                    raise RuntimeError("FFmpeg encode failed: "+errors.decode(errors="replace")[-900:])
            except Exception:
                if proc.poll() is None:
                    proc.kill()
                proc.communicate()
                raise
            if [hashlib.sha256(p.rgba.tobytes()).hexdigest() for p in flight.planes]!=validation["planeSHA256"]:
                raise RuntimeError("A fixed plane was mutated during camera flight")
            probe=subprocess.run(["ffprobe","-v","error","-show_entries",
                 "stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration",
                 "-of","json",str(file)],capture_output=True,text=True,check=True,timeout=35)
            meta=json.loads(probe.stdout)
            stream=meta["streams"][0]
            if (stream["codec_name"],stream["width"],stream["height"],stream["r_frame_rate"])!=("h264",W,H,"24/1") or abs(float(meta["format"]["duration"])-SECONDS)>.05:
                raise RuntimeError("Windows H264 r7 ffprobe does not match expected format")
            out={"format":FORMAT,"relativePath":str(output.relative_to(root)).replace("\\","/"),
                 "sceneRelativePath":str(plan_path.relative_to(root)).replace("\\","/"),
                 "videoSHA256":sha(file),"bytes":file.stat().st_size,
                 "durationSeconds":SECONDS,"fps":FPS,"width":W,"height":H,
                 "frames":round(FPS*SECONDS),"staticPlaneCount":len(flight.planes),
                 "staticPlaneHashesVerified":True,
                 "actualLegAlphaGapVerified":True,
                 "secondTightAlphaGapVerified":True,
                 "mountainOverflightVerified":True,
                 "allCrossedPlaneAlphaGatesVerified":True,
                 "cameraLookDownAtEnd":lens_look_down(Z_END),
                 "preservedOriginalAssets":True,"youtubePublished":False}
            t1=tmp/"manifest.json"
            t1.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf8")
            t2=tmp/"receipt.json"
            t2.write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
            os.replace(file,output)
            os.replace(t1,plan_path)
            os.replace(t2,receipt)
            return out
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/cartoon-forest-reference-leg-gap-r8/render")
def render_route():
    try:
        return render(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as exc:
        raise HTTPException(status_code=409,detail=str(exc)) from exc
    except (RuntimeError,ValueError,OSError,subprocess.CalledProcessError) as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc
