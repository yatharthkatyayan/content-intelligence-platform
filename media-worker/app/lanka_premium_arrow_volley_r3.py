"""Cinematic *r3* from one registered detailed arrow, using word-r5 camera rules.

Standalone opt-in Windows render, no override of r1 or other media paths.
Every wood/iron/solid feather pixel is fully opaque; only actual cutout edges
are antialiased. 2.5D original alpha sprite, not a 3D mesh.
"""
from __future__ import annotations

import json
import math
import os
import random
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from fastapi import APIRouter, HTTPException
from PIL import Image, ImageEnhance, ImageFilter

from . import lanka_premium_arrow_volley as v1

router = APIRouter()
FORMAT = "LANKA_PREMIUM_ARROW_R3_CONTINUOUS_OPAQUE_EXIT_BRIDGE"
OUTPUT_NAME = "lanka-arrow-single-instanced-multidepth-16x9-windows-r3.mp4"
SCENE_NAME = OUTPUT_NAME.replace(".mp4", ".json")
WIDTH, HEIGHT, FPS = v1.WIDTH, v1.HEIGHT, v1.FPS
SECONDS = 9.0
Z_END = 10.4
FOCAL = 835.0
SEED = 25102542
COUNT = 106
SOURCE_ID = "lanka.premium.arrow-single-07-dark-iron-crimson-feathers-high-detail"
# Absolute global world positions; neither sprites nor grouped 'layers' recenter.
CAMERA_WAYPOINTS = (
    (0.0, -.44, -.18),
    (1.85, .36, .23),
    (3.55, -.42, .32),
    (5.60, .48, -.29),
    (7.60, -.33, -.37),
    (9.20, .40, .30),
    (Z_END, .08, .07),
)
DEPTH_GROUPS = (
    ("hero-near-misses", 1.12, 2.90, 12),
    ("near-volley", 2.98, 5.02, 25),
    ("mid-flight-volley", 5.10, 7.48, 25),
    ("trailing-far-arrows", 7.56, 9.28, 16),
    ("exit-arrow-depth-bridge", 9.40, 13.65, 28),
)


def _hermite(a: float, b: float, da: float, db: float, u: float, delta: float) -> float:
    u2, u3 = u*u, u*u*u
    return ((2*u3-3*u2+1)*a + (u3-2*u2+u)*da*delta
            +(-2*u3+3*u2)*b + (u3-u2)*db*delta)


def camera_xy_at_z(z: float) -> tuple[float, float]:
    z = max(0.0, min(Z_END, z))
    for i in range(len(CAMERA_WAYPOINTS)-1):
        p, q = CAMERA_WAYPOINTS[i], CAMERA_WAYPOINTS[i+1]
        if z <= q[0]:
            dz = q[0]-p[0]
            u = (z-p[0])/dz
            def axis(index: int) -> float:
                prev = CAMERA_WAYPOINTS[max(0,i-1)]
                next_ = CAMERA_WAYPOINTS[min(len(CAMERA_WAYPOINTS)-1,i+2)]
                d0=(q[index]-prev[index])/(q[0]-prev[0])
                d1=(next_[index]-p[index])/(next_[0]-p[0])
                return _hermite(p[index],q[index],d0,d1,u,dz)
            return axis(1),axis(2)
    return CAMERA_WAYPOINTS[-1][1:]


def camera(t: float) -> tuple[float,float,float]:
    u = max(0.0,min(1.0,t/SECONDS))
    z = Z_END*(1-(1-u)**1.45)  # ONE global speed curve, no per-band smoothstep
    x,y = camera_xy_at_z(z)
    return z,x,y


def _world_radius(length: float, theta: float) -> tuple[float,float]:
    theta=math.radians(theta)
    # A deliberately conservative oriented envelope of projected arrow art.
    return (length*(.58*abs(math.cos(theta))+.26*abs(math.sin(theta)))+.21,
            length*(.58*abs(math.sin(theta))+.26*abs(math.cos(theta)))+.21)


def build_instances() -> list[dict]:
    """Four planned staged waves; single image referenced through real world XYZ."""
    rng=random.Random(SEED)
    items=[]
    for group,zmin,zmax,num in DEPTH_GROUPS:
        for j in range(num):
            index=len(items)
            z=zmin+(zmax-zmin)*(j+.22+.55*rng.random())/num
            cx,cy=camera_xy_at_z(z)
            if group=="hero-near-misses":
                length=rng.uniform(1.65,3.45)
                angle=rng.uniform(-32,18)
            elif group=="near-volley":
                length=rng.uniform(.76,1.85)
                angle=rng.uniform(-38,24)
            elif group=="mid-flight-volley":
                length=rng.uniform(.60,1.50)
                angle=rng.uniform(-48,25)
            else:
                length=rng.uniform(.38,.99)
                angle=rng.uniform(-34,22)
            if index % 13 == 0:
                angle += 45.0 # occasional genuine cross-line
            rx,ry=_world_radius(length,angle)
            sector=index%6
            # Designers place groups along asymmetric margins with an authored
            # alternating aperture through which the current camera can pass.
            if sector in (0,3):
                px=rng.choice((-1,1))*rng.uniform(rx+.09,rx+.70)
                py=rng.uniform(-.70,.70)
            elif sector in (1,4):
                px=rng.uniform(-1.10,1.10)
                py=rng.choice((-1,1))*rng.uniform(ry+.12,ry+.70)
            elif sector==2:
                px=rng.uniform(rx+.15,rx+1.3)
                py=rng.uniform(-ry,ry)
            else:
                px=-rng.uniform(rx+.15,rx+1.0)
                py=rng.uniform(-ry,ry)
            # Check the complete oriented envelope at the depth crossing; the
            # source is NEVER moved during compositing to evade the camera.
            if abs(px)<rx+.045 and abs(py)<ry+.045:
                px=math.copysign(rx+.27,px if abs(px)>0.01 else (1 if index%2 else -1))
            x,y=cx+px,cy+py
            items.append({
                "id":f"lanka-r2-{index+1:03d}",
                "majorLayer":"foreground-chaos", "sublayer":group,
                "sourceAsset":SOURCE_ID,
                "worldX":round(x,6),"worldY":round(y,6),"worldZ":round(z,6),
                "worldLength":round(length,6),
                "rotationDegrees":round(angle,3),
                "flipX":bool(index%19==0),
                "opacity":1.0,
                "material":"OPAQUE_SOLID",
                "travelVelocityX":0.0,"travelVelocityY":0.0,
            })
    return items


def validate_clearance(items: list[dict]) -> bool:
    for p in items:
        cx,cy=camera_xy_at_z(p["worldZ"])
        rx,ry=_world_radius(p["worldLength"],p["rotationDegrees"])
        if abs(p["worldX"]-cx)<rx+.035 and abs(p["worldY"]-cy)<ry+.035:
            return False
    return True


def prepared_opaque_arrow(path: Path) -> Image.Image:
    """Make dense solid source pixels opaque, preserve thin feather AA outline."""
    with Image.open(path) as original:
        rgba=original.convert("RGBA")
        rgba=rgba.crop(rgba.getchannel("A").getbbox())
        if rgba.width > 1500:
            rgba.thumbnail((1500,540),Image.Resampling.LANCZOS)
    data=np.array(rgba)
    alpha=data[:,:,3]
    # The upstream PNG has most 'solid' feathers alpha ~252. Restore full
    # coverage; do not erase genuinely soft antialias cutout edges.
    alpha=np.where(alpha>=225,255,np.where(alpha<=9,0,alpha)).astype(np.uint8)
    data[:,:,3]=alpha
    return Image.fromarray(data,"RGBA")


def _apply_depth_rgb(sprite: Image.Image, depth:float) -> Image.Image:
    # Atmospheric perspective affects COLOR, never alpha of actual solids.
    if depth<=4.0:
        return sprite
    fraction=min(.22,(depth-4)*.026)
    rgb=np.asarray(sprite.convert("RGB"),dtype=np.float32)
    tint=np.array((146,114,87),dtype=np.float32)
    rgb=np.clip(rgb*(1-fraction)+tint*fraction,0,255).astype(np.uint8)
    return Image.fromarray(np.dstack((rgb,np.asarray(sprite.getchannel("A")))),"RGBA")


def composite(frame: Image.Image, source: Image.Image, inst: dict,
              t: float,z:float,cx:float,cy:float) -> bool:
    depth=inst["worldZ"]-z
    if depth<=.10: return False
    wx,wy=inst["worldX"],inst["worldY"]
    xx=WIDTH/2+(wx-cx)*FOCAL/depth
    yy=HEIGHT/2-(wy-cy)*FOCAL/depth
    # Correct perspective and near-plane growth, including close edge crops.
    size=FOCAL*inst["worldLength"]/depth
    if size<12: return False
    if xx-size>WIDTH+130 or xx+size < -130 or yy-size>HEIGHT+130 or yy+size < -130:
        return False
    # Do not allocate gargantuan near-plane sprites which would be offscreen.
    if size>4200: return False
    iw=max(12,int(size))
    ih=max(5,int(size*source.height/source.width))
    rgba=source.resize((iw,ih),Image.Resampling.LANCZOS)
    if inst["flipX"]:
        rgba=rgba.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if inst["rotationDegrees"]:
        rgba=rgba.rotate(inst["rotationDegrees"],Image.Resampling.BICUBIC,expand=True)
    rgba=_apply_depth_rgb(rgba,depth)
    left=int(round(xx-rgba.width/2))
    top=int(round(yy-rgba.height/2))
    if left>=WIDTH or top>=HEIGHT or left+rgba.width<=0 or top+rgba.height<=0:
        return False
    # Clip to the output viewport to save CPU/memory at near-lens passes.
    x0,y0=max(0,left),max(0,top)
    x1,y1=min(WIDTH,left+rgba.width),min(HEIGHT,top+rgba.height)
    if x1<=x0 or y1<=y0:return False
    clip=rgba.crop((x0-left,y0-top,x1-left,y1-top))
    # RGBA cutout applied exactly once; solid interiors fully occlude.
    frame.paste(clip,(x0,y0),clip.getchannel("A"))
    return True


def render(media_root:Path) -> dict:
    root=media_root.resolve()
    video_dir=root/"videos"
    scene_dir=root/"scene-plans"
    video_dir.mkdir(parents=True,exist_ok=True)
    scene_dir.mkdir(parents=True,exist_ok=True)
    output=video_dir/OUTPUT_NAME
    manifest_path=scene_dir/SCENE_NAME
    sidecar=output.with_suffix(".json")
    if output.exists() or manifest_path.exists() or sidecar.exists():
        raise FileExistsError("Immutable r2 video or its metadata already exists")
    lock=output.with_suffix(".lock")
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    try:
        src,registered=v1.register_arrow(root)
        props=build_instances()
        if len(props)!=COUNT or not validate_clearance(props):
            raise RuntimeError("Invalid arrow prop count or physical camera crossing")
        original=prepared_opaque_arrow(src)
        if original.getchannel("A").getextrema()!=(0,255):
            raise RuntimeError("No true alpha or no solid coverage")
        bg=v1.backdrop()
        manifest={
            "schema":FORMAT,"category":"MULTILEVEL_MULTILAYER_VIDEO",
            "majorLayer":"foreground-chaos",
            "creativeScope":"ARROWS_ONLY_SUBLAYER_R3_SPATIAL_EXIT_BRIDGE",
            "sourceArt":registered,"instanceCount":len(props),
            "allInstancesShareSource":True,"depthBands":[g[0] for g in DEPTH_GROUPS],
            "camera":{"type":"GLOBAL_Z_EASE_OUT_C1_HERMITE_XY",
                "ZEnd":Z_END,"durationSeconds":SECONDS,
                "noPerLayerStops":True,"noPerLayerRecentering":True,
                "cameraWaypoints":[list(w) for w in CAMERA_WAYPOINTS],
                "validPhysicalApertures":True},
            "materials":{"solidAlpha":255,"alphaNearSolidThreshold":225,
                "atmosphericPerspective":"RGB_ONLY_NO_ALPHA_FADE"},
            "fps":FPS,"resolution":[WIDTH,HEIGHT],"durationSeconds":SECONDS,
            "instances":props
        }
        frames=int(FPS*SECONDS)
        with tempfile.TemporaryDirectory(prefix=".lanka-arrow-r2-",dir=video_dir) as td:
            td=Path(td)
            temp_mp4=td/OUTPUT_NAME
            temp_scene=td/SCENE_NAME
            temp_sidecar=td/(OUTPUT_NAME+".receipt.json")
            cmd=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
                "-f","rawvideo","-pixel_format","rgb24",
                "-video_size",f"{WIDTH}x{HEIGHT}","-framerate",str(FPS),
                "-i","pipe:0","-an","-c:v","libx264","-preset","ultrafast",
                "-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(temp_mp4)]
            worker=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            counts={}
            try:
                ordered=sorted(props,key=lambda p:-p["worldZ"])
                for i in range(frames):
                    time=i/FPS
                    z,cx,cy=camera(time)
                    frame=bg.copy()
                    count=0
                    for item in ordered:
                        count+=bool(composite(frame,original,item,time,z,cx,cy))
                    if i in (0,22,55,100,145,190,215):
                        counts[str(i)]=count
                    worker.stdin.write(frame.tobytes())
                worker.stdin.close()
                worker.stdin=None
                _,errors=worker.communicate(timeout=120)
                if worker.returncode:
                    raise RuntimeError("FFmpeg failed: "+errors.decode(errors="replace")[-900:])
            except Exception:
                if worker.poll() is None:worker.kill()
                worker.communicate()
                raise
            info=subprocess.run(["ffprobe","-v","error",
                "-show_entries","stream=width,height,r_frame_rate,nb_frames,codec_name:format=duration",
                "-of","json",str(temp_mp4)],capture_output=True,text=True,check=True,timeout=35)
            details=json.loads(info.stdout)
            stream=details["streams"][0]
            if ((stream["width"],stream["height"])!=(WIDTH,HEIGHT)
                or stream["r_frame_rate"]!="24/1"
                or abs(float(details["format"]["duration"])-SECONDS)>.06):
                raise RuntimeError("Wrong H264 r2 metadata")
            manifest["sampleProjectedInstancesVisible"]=counts
            temp_scene.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
            result={
                "format":FORMAT,"relativePath":str(output.relative_to(root)).replace("\\","/"),
                "sceneRelativePath":str(manifest_path.relative_to(root)).replace("\\","/"),
                "sourceSHA256":v1.SOURCE_SHA,
                "instanceCount":COUNT,"width":WIDTH,"height":HEIGHT,
                "fps":FPS,"frames":frames,"durationSeconds":SECONDS,
                "videoSHA256":v1.digest(temp_mp4),"bytes":temp_mp4.stat().st_size,
                "opacity":"FULLY_OPAQUE_SOLIDS_RGB_DEPTH_FOG_ONLY",
                "camera":"CONTINUOUS_GLOBAL_Z_C1_XY_TRUE_GAPS",
                "sampleProjectedInstancesVisible":counts,
            }
            temp_sidecar.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
            os.replace(temp_mp4,output)
            os.replace(temp_scene,manifest_path)
            os.replace(temp_sidecar,sidecar)
            return result
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r3/render")
def render_r3()->dict:
    try:
        return render(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as exc:
        raise HTTPException(status_code=409,detail=str(exc)) from exc
    except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError) as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc
