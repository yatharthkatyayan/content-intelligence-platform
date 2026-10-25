"""Owner-locked forward-Z illustrated-world depth journey, rendered ONLY on Windows worker.

Based on historical sandbox r3b staging, correcting its empty tail, 10fps and
lack of scene-2 reveal. Reuses the previously SHA-verified eight original
cartoon source props; never encodes / previews an MP4 in the assistant sandbox.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw

from .cartoon_forest_multilevel import (
    ATLAS_SHA, BUNDLED, load_assets, register_assets, sha,
)

router = APIRouter()
NAME = "cartoon-forest-forward-z-multilevel-depth-windows-r4.mp4"
FORMAT = "CARTOON_FOREST_DEPTH_FORWARD_Z_R4"
W, H, FPS, SECONDS = 1280, 720, 24, 10.0
GATE_Z = 9.6
END_Z = 12.5
FOCAL = 4.65


@dataclass(frozen=True)
class Prop:
    id: str
    asset: str
    x: float
    ground: float
    z: float
    height: float
    scene: str
    flip: bool = False
    bob: float = 0.0
    drift: float = 0.0


def stage() -> list[Prop]:
    """Art-direct a foreground forest, split mountain gate and deeper distinct grove.

    Source-image instances are fixed in one common XYZ space, not per-card
    film frames. The split mountain art is derived from one registered hillside
    cutout, but kept separate on the left/right so the center remains open.
    """
    return [
        Prop("s1-frame-olive", "olive_tree",-3.95, 1.06, 2.1, 930, "scene1"),
        Prop("s1-frame-pine", "pine_tree",4.15, 1.07, 2.4, 1010, "scene1", True),
        Prop("s1-near-rock-l", "rocks",-3.25, .72, 2.85, 255,"scene1"),
        Prop("s1-near-rock-r", "rocks",3.35, .72, 3.1, 250,"scene1",True),
        Prop("s1-mid-pine", "pine_tree",-2.48, .87,4.8, 385,"scene1"),
        Prop("s1-mid-olive", "olive_tree",2.52, .88,5.15,390,"scene1"),
        Prop("s1-walking-boy", "walk_boy",-.55,.77,5.2,420,"scene1",bob=3.5,drift=.40),
        Prop("s1-bush-l", "bush",-2.08,.77,6.35,173,"scene1"),
        Prop("s1-bush-r", "bush",2.15,.77,6.4,173,"scene1",True),
        Prop("s1-back-pine-l","pine_tree",-3.05,.89,7.70,278,"scene1"),
        Prop("s1-back-pine-r","pine_tree",3.18,.89,7.75,265,"scene1",True),
        Prop("s1-gate-left","gate_left",-3.75,.93,9.57,740,"scene1"),
        Prop("s1-gate-right","gate_right",3.70,.94,9.72,735,"scene1"),
        # The rear world is genuinely behind the gate, not a second flat backdrop.
        Prop("s2-distant-valley","hills",-.08,.92,27.0,900,"scene2"),
        Prop("s2-hill-ochre","gate_right",4.3,.90,23.0,700,"scene2"),
        Prop("s2-hill-sage","gate_left",-4.35,.90,22.7,700,"scene2"),
        Prop("s2-back-pine-l","pine_tree",-2.80,.85,19.0,335,"scene2"),
        Prop("s2-back-pine-r","pine_tree",2.75,.85,19.2,338,"scene2",True),
        Prop("s2-olive-left","olive_tree",-3.00,.82,17.2,370,"scene2"),
        Prop("s2-pine-right","pine_tree",3.13,.81,17.5,395,"scene2"),
        Prop("s2-idle-boy","idle_boy",.55,.79,16.8,360,"scene2",bob=1.4),
        Prop("s2-bare-left","bare_tree",-1.75,.81,18.0,230,"scene2"),
        Prop("s2-bush-left","bush",-2.25,.74,16.9,190,"scene2"),
        Prop("s2-bush-right","bush",2.15,.74,17.0,195,"scene2",True),
        Prop("s2-rock-left","rocks",-3.20,.71,15.6,182,"scene2"),
        Prop("s2-rock-right","rocks",3.18,.71,15.8,188,"scene2",True),
        Prop("s2-near-tree-l","pine_tree",-4.90,.91,15.0,500,"scene2"),
        Prop("s2-near-tree-r","olive_tree",4.85,.91,15.2,480,"scene2"),
    ]


def camera(t: float) -> tuple[float,float,float]:
    """One global easing curve, nonzero +Z velocity at both scene/gate passes."""
    u=max(0.0,min(1.0,t/SECONDS))
    z=END_Z*(1.0-(1.0-u)**1.33)
    # Small composed XY adjustments; never recenter at scene transitions.
    x=-.26+.39*u+.13*math.sin(u*math.pi*1.30)
    y=.045*math.sin(2.0*math.pi*u)
    return x,y,z


def assets_with_gate(images: dict[str,Image.Image])->dict[str,Image.Image]:
    h=images["hills"]
    # Crop from the original source with real alpha. Do not flatten onto sky.
    mid=h.width//2
    extended={**images,
       "gate_left":h.crop((0,0,mid+8,h.height)),
       "gate_right":h.crop((mid-8,0,h.width,h.height))}
    return extended


def backdrop(t:float)->Image.Image:
    im=Image.new("RGB",(W,H),(192,219,228))
    d=ImageDraw.Draw(im)
    for y in range(H):
        u=y/H
        d.line((0,y,W,y),fill=(round(190+36*u),round(221+10*u),round(233-48*u)))
    d.ellipse((970,78,1060,168),fill=(254,237,194))
    # Flat cartoon clouds are distinct elements of a distant painted matte.
    for cx,cy,sc in ((155,132,1.05),(532,168,.85),(1110,185,.90)):
        ivory=(250,238,219)
        d.ellipse((cx,cy+16*sc,cx+84*sc,cy+52*sc),fill=ivory)
        d.ellipse((cx+22*sc,cy,cx+108*sc,cy+55*sc),fill=ivory)
        d.ellipse((cx+78*sc,cy+12*sc,cx+160*sc,cy+55*sc),fill=ivory)
    d.polygon([(0,505),(195,491),(435,508),(685,493),(928,510),(1280,496),(1280,720),(0,720)],fill=(174,189,151))
    d.polygon([(0,570),(220,552),(452,572),(716,550),(1030,566),(1280,555),(1280,720),(0,720)],fill=(186,196,145))
    d.polygon([(0,629),(292,613),(577,621),(922,612),(1280,624),(1280,720),(0,720)],fill=(199,197,141))
    d.polygon([(120,720),(332,652),(546,632),(765,633),(997,656),(1185,720)],fill=(218,195,140))
    for i in range(37):
        x=(i*73+31)%W
        y=566+(i*19)%135
        d.arc((x-6,y-8,x+5,y+7),210,320,fill=(90,109,77),width=2)
    return im


def _appearance(o:Prop,t:float,cam:tuple[float,float,float]):
    cx,cy,cz=cam
    depth=o.z-cz
    if depth<=.32:
        return None
    scale=FOCAL/depth
    sx=W/2+(o.x-cx)*153*scale
    sy=561+(o.ground-.8-cy)*172*scale
    hh=o.height*scale*.58
    if o.bob: sy+=o.bob*math.sin(t*2.0*math.pi*1.7)
    if o.drift: sx+=o.drift*30*min(1,t/7)
    return sx,sy,hh,depth


def projected_visible_scene2(t:float)->int:
    """Cheap finite-stage check: Scene 2 must remain framed after gate crossing."""
    cam=camera(t)
    count=0
    for o in stage():
        if o.scene!="scene2": continue
        p=_appearance(o,t,cam)
        if p is None:continue
        sx,sy,hh,depth=p
        if not(10<hh<2000):continue
        # Conservative wide reach; actual compositor can add exact alpha bounds.
        if -600<sx<W+600 and -500<sy<H+750:
            count+=1
    return count


def draw_frame(t:float,images:dict[str,Image.Image],objects:list[Prop],
               scaled:dict|None=None)->tuple[Image.Image,list[str]]:
    scaled={} if scaled is None else scaled
    frame=backdrop(t)
    cam=camera(t)
    visible=[]
    for o in sorted(objects,key=lambda v:-v.z):
        p=_appearance(o,t,cam)
        if p is None:continue
        sx,sy,h,depth=p
        if h<8 or h>2400:continue
        native=images[o.asset]
        ih=max(3,int(round(h/2)*2))
        iw=max(3,int(round(ih*native.width/native.height/2)*2))
        if max(ih,iw)>2600:continue
        x=int(sx-iw/2)
        y=int(sy-ih)
        if x>=W or y>=H or x+iw<=0 or y+ih<=0:continue
        key=(o.asset,iw,ih,o.flip)
        spr=scaled.get(key)
        if spr is None:
            spr=native.resize((iw,ih),Image.Resampling.LANCZOS)
            if o.flip:spr=spr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            # Bounded cache: only modestly repeated sizes need reuse; no unbounded growth.
            if len(scaled)<550: scaled[key]=spr
        x0=max(0,x);y0=max(0,y);x1=min(W,x+iw);y1=min(H,y+ih)
        if x1<=x0 or y1<=y0:continue
        crop=spr.crop((x0-x,y0-y,x1-x,y1-y))
        # Solid cutouts have their original fully-opaque interiors; NEVER
        # lower alpha for distance, haze, scene crossing or translucency tricks.
        frame.paste(crop,(x0,y0),crop.getchannel("A"))
        visible.append(o.id)
    return frame,visible


def render(media_root:Path)->dict:
    root=media_root.resolve()
    movie_dir=root/"videos"
    scene_dir=root/"scene-plans"
    movie_dir.mkdir(parents=True,exist_ok=True)
    scene_dir.mkdir(parents=True,exist_ok=True)
    out=movie_dir/NAME
    scene=scene_dir/NAME.replace(".mp4",".json")
    receipt=out.with_suffix(".json")
    if any(p.exists() for p in (out,scene,receipt)):
        raise FileExistsError("Immutable Windows forest depth r4 already exists")
    lock=out.with_suffix(".lock")
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    try:
        images=load_assets(BUNDLED)
        registered=register_assets(root,images)
        images=assets_with_gate(images)
        objs=stage()
        if len(objs)<22 or len({o.id for o in objs})!=len(objs):
            raise ValueError("Insufficient distinct real prop instances")
        if camera(0)[2]>=GATE_Z or camera(SECONDS*.70)[2]<=GATE_Z:
            raise ValueError("Z flight does not traverse Scene 1 reveal gate on time")
        for sample_t in (SECONDS*.70,SECONDS*.85,SECONDS*.96):
            if projected_visible_scene2(sample_t)<7:
                raise ValueError(f"Second illustrated world not staged at t={sample_t}")
        json_scene={
          "format":FORMAT,"category":"MULTILEVEL_MULTILAYER_VIDEO",
          "creativeDirection":"FORWARD_Z_THROUGH_ILLUSTRATED_WORLD_TO_DEEPER_SCENE",
          "origin":"Earlier local forest r3b two-scene plan, corrected for empty tail and native 24fps Windows rendering",
          "firstScene":"cartoon woodland with walking character",
          "revealGate":"left and right mountains at Z approx 9.6",
          "secondScene":"distinct grove, hills and idle character staged Z15-27",
          "atlasSHA256":ATLAS_SHA,"sourceAssets":list(registered["assets"]),
          "instanceCount":len(objs),"objects":[asdict(o) for o in objs],
          "durationSeconds":SECONDS,"resolution":[W,H],"fps":FPS,
          "gateWorldZ":GATE_Z,"cameraEndWorldZ":END_Z,
          "noPerPlaneStops":True,"noHorizontalSideScroll":True,
          "material":"REAL_ALPHA_SOLIDS_NOT_TRANSPARENT",
          "cameraSamples":[{"t":round(t,2),"xyz":[round(v,4) for v in camera(t)]} for t in
               (0.0,2.0,4.0,5.0,6.5,7.5,8.5,9.5,9.96)]
        }
        sample_frames=(0,48,95,130,160,190,215,239)
        with tempfile.TemporaryDirectory(prefix=".cartoon-forest-r4-",dir=movie_dir) as tmp:
            td=Path(tmp)
            temp_video=td/NAME
            process=subprocess.Popen([
              "ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
              "-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
              "-i","pipe:0","-an","-c:v","libx264","-preset","ultrafast",
              "-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(temp_video)
            ],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            counts={}
            cache={}
            try:
                for i in range(FPS*int(SECONDS)):
                    t=i/FPS
                    frame,ids=draw_frame(t,images,objs,cache)
                    if i in sample_frames:
                        counts[str(i)]={"count":len(ids),
                          "scene1":sum(name.startswith("s1") for name in ids),
                          "scene2":sum(name.startswith("s2") for name in ids),
                          "visibleIds":ids}
                    process.stdin.write(frame.tobytes())
                process.stdin.close();process.stdin=None
                _,errors=process.communicate(timeout=90)
                if process.returncode:
                    raise RuntimeError("FFmpeg render failed: "+errors.decode(errors="replace")[-1200:])
            except Exception:
                if process.poll() is None:process.kill()
                process.communicate()
                raise
            probe=subprocess.run(["ffprobe","-v","error","-show_entries",
                "stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size",
                "-of","json",str(temp_video)],capture_output=True,text=True,check=True,timeout=35)
            info=json.loads(probe.stdout)
            stream=info["streams"][0]
            if ((stream["width"],stream["height"])!=(W,H)
                or stream["r_frame_rate"]!="24/1"
                or abs(float(info["format"]["duration"])-SECONDS)>.06):
                raise RuntimeError("Windows output codec/dimensions/frame rate failed")
            if counts["239"]["scene2"]<6:
                raise RuntimeError("Scene 2 disappeared from the final frames")
            json_scene["sampledVisibleProps"]=counts
            scene_tmp=td/"scene.json"
            scene_tmp.write_text(json.dumps(json_scene,indent=2)+"\n",encoding="utf-8")
            data={
                "format":FORMAT,"relativePath":str(out.relative_to(root)).replace("\\","/"),
                "sceneRelativePath":str(scene.relative_to(root)).replace("\\","/"),
                "fps":FPS,"width":W,"height":H,"durationSeconds":SECONDS,
                "frames":FPS*int(SECONDS),"sourceAtlasSha256":ATLAS_SHA,
                "instances":len(objs),"videoSha256":sha(temp_video),
                "bytes":temp_video.stat().st_size,
                "gateCrossed":True,
                "cameraZAtGate":GATE_Z,
                "cameraZAtEnd":round(camera(SECONDS)[2],3),
                "sampledVisibleProps":counts,
                "notes":"Real Windows worker rendered output only; no assistant-local video."
            }
            rec_tmp=td/"receipt.json"
            rec_tmp.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
            os.replace(temp_video,out)
            os.replace(scene_tmp,scene)
            os.replace(rec_tmp,receipt)
            return data
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/cartoon-forest-forward-z-r4/render")
def render_route():
    try:
        return render(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as ex:
        raise HTTPException(status_code=409,detail=str(ex)) from ex
    except (RuntimeError,ValueError,OSError,subprocess.CalledProcessError) as ex:
        raise HTTPException(status_code=400,detail=str(ex)) from ex
