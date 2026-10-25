"""Battle of Lanka: opt-in horizontal, independent RGBA foreground chaos props.

Illustrated original *motion/placement prototype* for a future long-form 16:9
Ramayana battlefield. It does not imply these drawings are existing character
or episode assets. No dependencies on other video pipeline defaults.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw, ImageFilter

from .multiplane_depth_travel import image_digest

router = APIRouter()
FORMAT = "LANKA_FOREGROUND_CHAOS_MULTIPLANE_L1_V1"
OUTPUT_NAME = "lanka-foreground-chaos-layer01-landscape-r1.mp4"
OUTPUT_NAME_R2 = "lanka-foreground-chaos-layer01-landscape-dense-r2.mp4"
SIZE = (1920, 1080)
FPS = 24
SECONDS = 10.0
Z_END = 8.90
FOCAL = 1.85
SEED = 251025
ASSET_ROOT = "props/ramayana/lanka-foreground-chaos-v1"
KINDS = ("arrow", "broken-arrow", "spear", "banner", "shield",
         "blade", "splinters", "smoke", "cloth", "embers")
PALETTE = {
    "gold": (207, 154, 79, 255),
    "gold_light": (251, 207, 127, 255),
    "steel": (126, 145, 155, 255),
    "steel_light": (207, 207, 193, 255),
    "dark_iron": (43, 51, 56, 255),
    "wood": (81, 50, 40, 255),
    "wood_light": (149, 96, 59, 255),
    "red": (117, 40, 37, 255),
    "red_high": (174, 60, 45, 255),
}
PLANS = (
    # Intentionally not uniformly spaced. Each entry is a separate alpha sprite.
    ("banner", 1.16, 1.37), ("arrow", 1.52, .96),
    ("splinters", 1.78, .89), ("smoke", 2.04, 1.55),
    ("broken-arrow", 2.37, .73), ("shield", 2.71, 1.43),
    ("embers", 3.02, .57), ("spear", 3.24, 1.16),
    ("cloth", 3.53, 1.49), ("arrow", 3.81, .55),
    ("banner", 4.08, .97), ("splinters", 4.42, .68),
    ("smoke", 4.66, 1.31), ("blade", 4.94, 1.03),
    ("arrow", 5.22, 1.52), ("broken-arrow", 5.55, .63),
    ("shield", 5.89, .91), ("cloth", 6.16, 1.17),
    ("spear", 6.52, .82), ("embers", 6.82, .55),
    ("smoke", 7.15, 1.49), ("banner", 7.44, .76),
    ("blade", 7.73, 1.04), ("splinters", 8.05, .58),
    ("arrow", 8.34, .78),
)
# Predefined narrative exposure sections, not locked timeline for future layers.
# R2 appends (never modifies) the original twenty-five immutable sprite identities.
# Higher density includes genuinely small nearby embers and large off-axis
# weapons/flags; far objects remain visible after the original Z=8.05 cluster.
EXTRA_R2_PLANS = tuple((
    ("banner","arrow","splinters","smoke","broken-arrow","shield",
     "embers","spear","cloth","blade")[((j*13)+j//7)%10],
    round(1.11 + 8.72*(j+.27)/70,3),
    round(.33 + 1.82*((j*37+19)%71)/71,3),
) for j in range(70))
PLANS_R2 = PLANS + EXTRA_R2_PLANS

CAMERA_WAYPOINTS = (
    (0.0, -75.0, 15.0),
    (2.3, 135.0, -105.0),
    (4.7, -175.0, 118.0),
    (6.9, 105.0, 84.0),
    (8.9, 235.0, -85.0),
)


@dataclass(frozen=True)
class Prop:
    name: str
    kind: str
    z: float
    x: float
    y: float
    scale: float
    angle: float
    image: Image.Image


def _catmull(v0: float, v1: float, v2: float, v3: float, u: float) -> float:
    """Continuous, same-derivative piecewise cubic camera path."""
    return .5 * (2*v1 + (-v0+v2)*u +
                 (2*v0-5*v1+4*v2-v3)*u*u +
                 (-v0+3*v1-3*v2+v3)*u*u*u)


def camera_xy(z: float) -> tuple[float, float]:
    if z <= CAMERA_WAYPOINTS[0][0]:
        return CAMERA_WAYPOINTS[0][1:]
    if z >= CAMERA_WAYPOINTS[-1][0]:
        return CAMERA_WAYPOINTS[-1][1:]
    for i in range(len(CAMERA_WAYPOINTS)-1):
        a, b = CAMERA_WAYPOINTS[i], CAMERA_WAYPOINTS[i+1]
        if a[0] <= z <= b[0]:
            u = (z-a[0])/(b[0]-a[0])
            def axis(k: int) -> float:
                before = CAMERA_WAYPOINTS[max(0,i-1)][k]
                after = CAMERA_WAYPOINTS[min(len(CAMERA_WAYPOINTS)-1,i+2)][k]
                return _catmull(before, a[k], b[k], after, u)
            return axis(1), axis(2)
    raise AssertionError("No camera interval")


def camera_state(t: float) -> tuple[float, float, float]:
    # Nonstop forward flight, only slightly slower at the end. No per-prop stop.
    u = max(0.0,min(1.0,t/SECONDS))
    z = Z_END*(.81*u + .19*(1.0-(1.0-u)**2))
    x, y = camera_xy(z)
    return z, x, y


def _stroke(draw: ImageDraw.ImageDraw, coords, color, width=4):
    draw.line(coords, fill=color, width=width, joint="curve")


def draw_prop(kind: str, seed: int) -> Image.Image:
    """Draw once to a reusable transparent PNG (deliberately no opaque matte)."""
    rng = random.Random(seed)
    w, h = 600, 360
    im = Image.new("RGBA",(w,h),(0,0,0,0))
    d = ImageDraw.Draw(im)
    dark, wood = PALETTE["dark_iron"], PALETTE["wood"]
    gold, warm = PALETTE["gold"], PALETTE["gold_light"]
    steel, glint = PALETTE["steel"], PALETTE["steel_light"]
    red, redhi = PALETTE["red"], PALETTE["red_high"]
    if kind in ("arrow","broken-arrow"):
        # Different-length ash shafts, copper bindings and double flights.
        broken = kind == "broken-arrow"
        a,b = (58,272),(541,95)
        if broken:
            _stroke(d,[a,(281,190)],wood,13)
            _stroke(d,[(315,176),b],wood,11)
            d.polygon(((280,182),(298,197),(307,180),(295,162)),fill=(226,177,123,255))
        else:
            _stroke(d,[a,b],wood,13)
        _stroke(d,[(72,265),(526,99)],(195,127,76,255),3)
        d.polygon(((533,98),(592,70),(564,114),(542,107)),fill=steel)
        d.polygon(((546,94),(585,77),(558,104)),fill=glint)
        for k in range(4):
            xx=55+16*k
            yy=272-6*k
            d.polygon(((xx,yy),(xx-38,yy-32-5*k),(xx+17,yy-5)),fill=(171,143,107,245))
            _stroke(d,[(xx-15,yy-15),(xx+15,yy-4)],(224,192,139,255),2)
    elif kind=="spear":
        _stroke(d,[(68,304),(543,65)],wood,17)
        _stroke(d,[(77,293),(524,70)],(177,116,67,255),4)
        d.polygon(((528,78),(557,18),(588,15),(572,61),(547,86)),
                  fill=(130,146,148,255))
        d.polygon(((553,46),(585,17),(562,60)),fill=glint)
        d.polygon(((468,109),(420,118),(461,141),(505,95)), fill=red)
        for k in range(6):
            x=435+k*9
            _stroke(d,[(x,108+k*2),(x+15,145+k*4)],(205,131,75,240),2)
    elif kind=="banner":
        # Real cloth-shaped silhouette on transparent pixels; ragged trailing hems.
        _stroke(d,[(136,348),(145,22)],wood,13)
        _stroke(d,[(143,28),(143,308)],(205,153,85,255),3)
        d.ellipse((131,9,157,36),fill=warm)
        d.polygon(((147,49),(290,50),(360,87),(476,61),
                   (458,110),(500,130),(450,160),(366,139),
                   (273,154),(220,137),(147,144)),fill=red)
        d.polygon(((147,49),(283,52),(343,93),(423,76),
                   (353,111),(270,104),(147,112)),fill=redhi)
        d.line([(149,50),(290,54),(364,89),(470,63)],fill=gold,width=7)
        d.line([(147,144),(255,150),(367,139),(452,158)],fill=(225,159,92,255),width=4)
        for j in range(7):
            x=210+j*37
            _stroke(d,[(x,93),(x+8,118)],(216,145,77,180),2)
        for j in range(7):
            x=405+j*13
            _stroke(d,[(x,139+j%3*5),(x+12,160+j%4*8)],(182,65,46,225),3)
    elif kind=="shield":
        d.ellipse((143,35,456,347),fill=(56,59,57,255))
        d.ellipse((152,45,446,336),fill=gold)
        d.ellipse((168,59,432,322),fill=(74,50,44,255))
        d.ellipse((185,76,415,303),fill=(114,72,56,255))
        for a in range(0,360,30):
            theta=math.radians(a)
            xx=300+131*math.cos(theta)
            yy=191+131*math.sin(theta)
            d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=(244,194,109,255))
        for j in range(10):
            x=rng.randint(214,384); y=rng.randint(99,280)
            _stroke(d,[(x,y),(x+rng.randint(-21,21),y+rng.randint(21,74))],(56,42,38,160),2)
        d.ellipse((253,145,345,237),fill=gold)
        d.ellipse((271,160,332,222),fill=glint)
        d.arc((163,53,434,328),50,245,fill=(250,201,117,250),width=5)
    elif kind=="blade":
        d.polygon(((58,294),(452,81),(557,52),(497,133),(86,311)),
                  fill=(110,132,142,255))
        d.polygon(((95,293),(465,92),(539,63),(460,111)),fill=glint)
        _stroke(d,[(113,265),(62,322)],gold,16)
        _stroke(d,[(80,287),(35,260)],(64,51,40,255),20)
        d.ellipse((32,251,56,273),fill=warm)
        _stroke(d,[(116,253),(125,296)],(214,157,89,255),11)
    elif kind=="splinters":
        for j in range(13):
            x=rng.randint(55,540);y=rng.randint(45,324)
            span=rng.randint(17,80); rise=rng.randint(-35,35)
            col=(rng.randint(92,153),rng.randint(56,103),rng.randint(35,64),255)
            d.polygon(((x,y),(x+span,y+rise),(x+span//3,y+9)),fill=col)
            _stroke(d,[(x+2,y+1),(x+span-5,y+rise)],(210,147,81,170),2)
    elif kind=="smoke":
        colors=[(102,91,88,42),(126,103,80,37),(138,114,83,46),(65,66,69,47)]
        for j in range(16):
            x=rng.randint(60,540);y=rng.randint(95,300); r=rng.randint(40,117)
            d.ellipse((x-r,y-r//2,x+r,y+r//2),fill=colors[j%len(colors)])
        im=im.filter(ImageFilter.GaussianBlur(11))
    elif kind=="cloth":
        d.polygon(((25,144),(147,93),(234,110),(341,56),(477,80),
                   (537,48),(518,139),(414,166),(331,142),(251,219),
                   (156,192),(94,272)),fill=(153,56,42,242))
        d.line([(27,146),(145,95),(245,115),(337,58),(480,83)],fill=gold,width=7)
        for j in range(8):
            x=115+j*47
            _stroke(d,[(x,150),(x+17,182+j%3*12)],(222,119,73,215),3)
    elif kind=="embers":
        for j in range(34):
            x=rng.randint(20,575); y=rng.randint(20,345)
            radius=rng.randint(2,7)
            c=(255,rng.randint(124,211),rng.randint(44,99),rng.randint(130,245))
            d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=c)
            _stroke(d,[(x-2,y+radius*2),(x+1,y-radius*2)],(*c[:3],95),2)
    else:
        raise ValueError("Unrecognized original prop")
    if kind not in ("smoke","embers") and rng.random()>.4:
        # Subtle irregular aging/grime in local cutout, no background fill.
        overlay=Image.new("RGBA",im.size,(0,0,0,0))
        grime=ImageDraw.Draw(overlay)
        for _ in range(25):
            x=rng.randint(10,580); y=rng.randint(10,340)
            grime.line((x,y,x+rng.randint(3,18),y-2),fill=(32,27,28,17),width=1)
        overlay.putalpha(Image.composite(overlay.getchannel("A"),Image.new("L",im.size),im.getchannel("A")))
        im=Image.alpha_composite(im,overlay)
    return im


def build_props(seed: int = SEED, revision: str = "r1") -> list[Prop]:
    if revision not in ("r1","r2"):
        raise ValueError("Unknown foreground scene revision")
    plans = PLANS if revision == "r1" else PLANS_R2
    rng = random.Random(seed)
    props=[]
    for index,(kind,z,size) in enumerate(plans):
        theta=(2*math.pi*((index*.61803398875)%1)+rng.uniform(-.25,.25))
        # Vary apparent near/far sizes. Keep the *actual world-flight path* in
        # transparent clearance, rather than pretending passage by alpha fading.
        radius=(rng.uniform(620,1330)+max(0.0,size-1.0)*195
                if index<25 else rng.uniform(300,810)+max(0.0,size-1.0)*155)
        px,py=camera_xy(z)
        x=px+radius*math.cos(theta)*1.25
        y=py+radius*math.sin(theta)*.85
        # Constrain authored centers to actual camera clearance. This is
        # pre-render scene placement, never an on-frame object recenter.
        rx=300*size+110
        ry=180*size+110
        if abs(x-px)<rx and abs(y-py)<ry:
            # Always route collision candidates farther outward in world X.
            x=px+(rx+35)*(1 if x>=px else -1)
        angle=rng.uniform(-24,24) if kind in ("arrow","broken-arrow","spear","blade") else rng.uniform(-9,9)
        props.append(Prop(f"{index+1:02d}-{kind}",kind,z,x,y,size,angle,
                          draw_prop(kind,seed+index*71)))
    return props


def safe_clearance(props: list[Prop], min_padding: float = 90.0) -> bool:
    """Conservative physical XY cutout envelope check at each Z crossing."""
    for p in props:
        x,y=camera_xy(p.z)
        # Rectangular bound is conservative; use true alpha for sampled pixel QA.
        rx=300*p.scale+min_padding
        ry=180*p.scale+min_padding
        if abs(x-p.x)<rx and abs(y-p.y)<ry:
            return False
    return True


def _background(size: tuple[int,int]) -> Image.Image:
    """Opaque distant atmospheric matte, *not* a second battlefield story."""
    w,h=size
    bg=Image.new("RGB",size)
    pixels=ImageDraw.Draw(bg)
    for y in range(h):
        v=y/h
        # Orange dust on horizon, indigo in upper sky, dark soil under horizon.
        dusk=(math.sin(v*math.pi*.85)**2)
        color=(int(24+108*dusk+52*v), int(27+45*dusk+20*v),int(49+11*dusk-19*v))
        pixels.line((0,y,w,y),fill=color)
    # Far red sun half hidden by smoke; diffuse rings suggest haze.
    cx,cy=int(w*.72),int(h*.42)
    for r in range(int(h*.16),int(h*.03),-7):
        c=int(80+100*(1-r/(h*.18)))
        pixels.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(min(234,c+55), min(165,c+6),min(110,c//2+14)))
    horizon=int(h*.68)
    # Distant indistinct mountains and battleground smoke, no actor reveals.
    skyline=[(0,h),(0,horizon+58)]
    for k in range(22):
        xx=int(w*k/21)
        skyline.append((xx,int(horizon+43*math.sin(k*.93)+16*math.cos(k*1.8))))
    skyline.extend([(w,h)])
    pixels.polygon(skyline, fill=(62,53,52))
    pixels.rectangle((0,int(h*.82),w,h),fill=(47,38,37))
    for j in range(13):
        y=int(h*(.82+j*.015))
        pixels.line((0,y,w,y),fill=(55+j*2,43+j,40+j),width=1)
    return bg


def _background_r2(size: tuple[int,int]) -> Image.Image:
    """Atmospheric war-cloud matte; only a distant plate, not Layer 2 combat."""
    rng=random.Random(SEED + 200)
    base=_background(size).convert("RGBA")
    w,h=size
    haze=Image.new("RGBA",size,(0,0,0,0))
    d=ImageDraw.Draw(haze,"RGBA")
    # Widely overlapping warm and charcoal drifting smoke is deliberately
    # irregular rather than a stack of hard-edged geometric mountains.
    for i in range(72):
        x=rng.randint(-150,w+150)
        y=rng.randint(int(h*.16),int(h*.93))
        radius=rng.randint(70,250)
        color=((33,32,38,33) if i%3 else (169,108,71,33))
        d.ellipse((x-radius,y-radius//3,x+radius,y+radius//2),fill=color)
    haze=haze.filter(ImageFilter.GaussianBlur(max(5,w//65)))
    base=Image.alpha_composite(base,haze)
    fine=ImageDraw.Draw(base,"RGBA")
    # Nearly indecipherable distant standards evoke battle scale without
    # prematurely rendering armies from Major Layer 2.
    for i in range(37):
        x=int((i+.32)*w/37)+rng.randint(-15,15)
        y=int(h*(.76+rng.random()*.035))
        height=rng.randint(12,42)
        fine.line((x,y,x+3,y-height),fill=(24,23,27,115),width=2)
        fine.polygon(((x+3,y-height),(x+19,y-height+6),(x+2,y-height+14)),
                     fill=(39,26,31,95))
    for i in range(240):
        x=rng.randrange(w);y=rng.randint(int(h*.48),h-1)
        rr=rng.choice((1,1,1,2))
        fine.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(244,176,100,rng.randint(20,55)))
    return base.convert("RGB")


def _project_sprite(canvas: Image.Image,p:Prop,z:float,camx:float,camy:float,t:float):
    distance=p.z-z
    if distance<=.045:
        return
    scale=FOCAL/distance * p.scale * (canvas.width/SIZE[0])
    if scale < .095: return
    pixel_scale=canvas.width/SIZE[0]
    x=canvas.width/2+(p.x-camx)*FOCAL/distance*pixel_scale
    y=canvas.height/2+(p.y-camy)*FOCAL/distance*pixel_scale
    iw=max(1,int(p.image.width*scale))
    ih=max(1,int(p.image.height*scale))
    # Offscreen rejection avoids huge temporary images at a near-plane pass.
    if x+iw/2 < -80 or x-iw/2>canvas.width+80 or y+ih/2<-80 or y-ih/2>canvas.height+80:
        return
    if max(iw,ih)>4500:
        return
    sprite=p.image.resize((iw,ih), Image.Resampling.BICUBIC)
    if p.angle:
        sprite=sprite.rotate(p.angle+math.sin(t*1.4+p.z)*1.15,
                             Image.Resampling.BICUBIC,expand=True)
    xx=round(x-sprite.width/2)
    yy=round(y-sprite.height/2)
    canvas.paste(sprite,(xx,yy),sprite)


def frame_at(t: float, props: list[Prop], background: Image.Image,
             output_size: tuple[int,int]=SIZE) -> Image.Image:
    z,cx,cy=camera_state(t)
    if background.size != output_size: raise ValueError("Background size mismatch")
    frame=background.convert("RGBA")
    # Far-to-near compositing gives deterministic occlusion.
    for p in sorted(props,key=lambda item:-item.z):
        _project_sprite(frame,p,z,cx,cy,t)
    # Atmospheric floaters create fine near/far scale cues, but no fake cut.
    d=ImageDraw.Draw(frame,"RGBA")
    w,h=output_size
    for k in range(27):
        phase=k*2.39996
        xx=(math.sin(phase)*.5+.5)*w + math.sin(t*.9+k)*18
        yy=(math.cos(phase*1.27)*.5+.5)*h -t*(4+k%7)
        if 0<=xx<w and 0<=yy<h:
            rr=1+(k%3)
            d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(236,190,112,60+10*(k%5)))
    return frame.convert("RGB")


def _save_reusable_props(root: Path, props: list[Prop]) -> list[dict]:
    base=(root/"images"/ASSET_ROOT).resolve()
    if not base.is_relative_to(root.resolve()/"images"):
        raise ValueError("Asset root traversal")
    base.mkdir(parents=True, exist_ok=True)
    manifest=[]
    for p in props:
        path=base/(p.name+".png")
        if path.exists():
            with Image.open(path) as previous:
                if previous.mode!="RGBA" or previous.size!=p.image.size or previous.tobytes()!=p.image.tobytes():
                    raise FileExistsError("Collision in immutable prop asset: "+p.name)
        else:
            temp=path.with_name(path.name+".tmp")
            p.image.save(temp, format="PNG")
            os.replace(temp,path)
        manifest.append({
            "id":p.name,"kind":p.kind,"path":str(path.relative_to(root)),
            "sha256":image_digest(path),"size":list(p.image.size),
            "hasAlpha":True,"world":{"x":round(p.x,2),"y":round(p.y,2),
            "z":p.z,"scale":p.scale,"rotation":round(p.angle,2)},
            "provenance":"original locally drawn transparent sprite; concept quality, not AI photograph"
        })
    return manifest


def render_foreground(root: Path, *, size: tuple[int,int]=SIZE,
                      fps: int=FPS, seconds: float=SECONDS,
                      name: str=OUTPUT_NAME, revision: str="r1") -> dict:
    root=root.resolve()
    if size[0]*9!=size[1]*16 or size[0]<320 or size[0]>1920:
        raise ValueError("Only bounded 16:9 horizontal previews supported")
    if not 1<=seconds<=12 or fps not in (12,24):
        raise ValueError("Unbounded rendering disabled")
    if revision not in ("r1","r2"):
        raise ValueError("Unsupported foreground revision")
    expected=OUTPUT_NAME_R2 if revision=="r2" else OUTPUT_NAME
    if name!=expected and not name.startswith("test-lanka-"):
        raise ValueError("Output path not allowlisted")
    folder=root/"videos";folder.mkdir(parents=True,exist_ok=True)
    output=folder/name; sidecar=output.with_suffix(".json"); lock=output.with_suffix(".lock")
    if output.exists() or sidecar.exists():raise FileExistsError("Immutable foreground output exists")
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    try:
        props=build_props(revision=revision)
        if not safe_clearance(props):
            raise RuntimeError("An authored prop intrudes into the camera flight path")
        asset_manifest=_save_reusable_props(root,props)
        bg=_background_r2(size) if revision=="r2" else _background(size)
        total=round(fps*seconds)
        # Render projection itself scales to preview dimensions; world props
        # and global camera coordinates never get rewritten or recentered.
        with tempfile.TemporaryDirectory(prefix=".lanka-l1-",dir=folder) as td:
            temp=Path(td)/name
            cmd=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
                 "-f","rawvideo","-pixel_format","rgb24","-video_size",
                 f"{size[0]}x{size[1]}","-framerate",str(fps),"-i","pipe:0",
                 "-an","-c:v","libx264","-preset","veryfast","-crf","19",
                 "-pix_fmt","yuv420p","-movflags","+faststart",str(temp)]
            p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            try:
                for i in range(total):
                    t=i/fps * (SECONDS/seconds)
                    frame=frame_at(t,props,bg,size)
                    p.stdin.write(frame.tobytes())
                p.stdin.close()
                p.stdin=None
                _,err=p.communicate(timeout=90)
                if p.returncode:
                    raise RuntimeError("FFmpeg lanka L1 error: "+err.decode(errors="replace")[-650:])
            except Exception:
                if p.poll() is None:p.kill()
                p.communicate()
                raise
            metadata=subprocess.run(["ffprobe","-v","error","-show_entries",
                "stream=width,height,r_frame_rate,nb_frames:format=duration",
                "-of","json",str(temp)],capture_output=True,text=True,
                check=True,timeout=30)
            probe=json.loads(metadata.stdout)
            stream=next((s for s in probe["streams"] if s.get("width")==size[0]),None)
            if not stream or stream.get("height")!=size[1] or abs(float(probe["format"]["duration"])-seconds)>.05:
                raise RuntimeError("Incorrect 16:9 render metadata")
            data={
                "formatType":FORMAT,"revision":revision,
                "relativePath":str(output.relative_to(root)),
                "width":size[0],"height":size[1],"fps":fps,
                "durationSeconds":float(probe["format"]["duration"]),
                "frames":total,"props":asset_manifest,
                "camera":{"mode":"CONTINUOUS_WORLD_FIXED_XY_Z",
                          "waypoints":CAMERA_WAYPOINTS,"forwardZ":Z_END,
                          "passesPhysicalXYClearance":safe_clearance(build_props(revision=revision))},
                "majorLayer":"foreground-chaos","futureLayersExcluded":True,
                "artStyle":"procedural original cinematic illustration prototype",
                "audio":"none","seed":SEED,"sha256":image_digest(temp),
                "bytes":temp.stat().st_size
            }
            receipt=Path(td)/sidecar.name
            receipt.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
            os.replace(temp,output)
            os.replace(receipt,sidecar)
            return data
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/lanka-foreground-r1/render")
def render_lanka_foreground_r1() -> dict:
    try:
        return render_foreground(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as exc:
        raise HTTPException(status_code=409,detail=str(exc)) from exc
    except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError) as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc


@router.post("/api/v1/media/multiplane-depth-travel/lanka-foreground-r2/render")
def render_lanka_foreground_r2() -> dict:
    try:
        return render_foreground(Path(os.getenv("MEDIA_ROOT","/app/generated")),
                                 name=OUTPUT_NAME_R2,revision="r2")
    except FileExistsError as exc:
        raise HTTPException(status_code=409,detail=str(exc)) from exc
    except (ValueError,RuntimeError,OSError,subprocess.CalledProcessError) as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc
