"""Owner-authorized premium single-arrow instancing on the Windows media worker.

One *real RGBA asset*, a hundred independently placed/rotated/scaled world sprites;
no SVG arrows, no baked multi-arrow source planes and no source footage re-use.
The asset is immutable inside the repository and indexed non-destructively on
Windows when the opt-in render is requested. Prior output files remain untouched.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw, ImageFilter

router = APIRouter()
FPS = 24
WIDTH, HEIGHT = 1280, 720
SECONDS = 9
INSTANCE_COUNT = 100
SEED = 18271
Z_END = 10.6
FOCAL = 840.0
SOURCE_SHA = "2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6"
SOURCE_FILE = "arrow-single-07-dark-iron-crimson-feathers-high-detail.png"
ASSET_REL = Path("props/ramayana/lanka-foreground-chaos/premium/arrow-singles") / SOURCE_FILE
SCENE_NAME = "lanka-arrow-single-instanced-multidepth-16x9-windows-r1.json"
OUTPUT_NAME = "lanka-arrow-single-instanced-multidepth-16x9-windows-r1.mp4"
FORMAT = "LANKA_PREMIUM_SINGLE_ARROW_MULTIDEPTH_WINDOWS_V1"


def digest(path: Path) -> str:
    hash_value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hash_value.update(chunk)
    return hash_value.hexdigest()


def bundled_source() -> Path:
    # __file__ resides under media-worker/app; premium source is in the worker repo.
    return Path(__file__).resolve().parents[1] / "assets" / "lanka" / SOURCE_FILE


def register_arrow(media_root: Path) -> tuple[Path, dict]:
    source = bundled_source()
    if not source.is_file() or source.is_symlink() or digest(source) != SOURCE_SHA:
        raise ValueError("Exact premium arrow source missing or fingerprint changed")
    with Image.open(source) as artwork:
        if artwork.mode != "RGBA" or artwork.size != (2172, 724):
            raise ValueError("Expected original high-resolution RGBA arrow")
        if artwork.getchannel("A").getextrema() != (0, 255):
            raise ValueError("Not a cutout with real transparent alpha")
    imgroot = media_root / "images"
    canonical = imgroot / ASSET_REL
    if canonical.is_symlink():
        raise ValueError("Refusing symlink registered asset")
    canonical.parent.mkdir(parents=True, exist_ok=True)
    if canonical.exists():
        if digest(canonical) != SOURCE_SHA:
            raise FileExistsError("Different premium image already exists at canonical path")
    else:
        with tempfile.NamedTemporaryFile(dir=canonical.parent, prefix=".arrow-", suffix=".png", delete=False) as tmp:
            staging = Path(tmp.name)
        try:
            shutil.copyfile(source, staging)
            if digest(staging) != SOURCE_SHA:
                raise ValueError("Arrow transfer lost byte identity")
            os.replace(staging, canonical)
        finally:
            staging.unlink(missing_ok=True)
    record = {
        "id": "lanka.premium.arrow-single-07-dark-iron-crimson-feathers-high-detail",
        "collection": "ramayana/lanka-foreground-chaos/premium/arrow-singles",
        "path": str(ASSET_REL).replace("\\", "/"),
        "description": "Original worn iron arrow with a brown wood shaft and crimson fletching, isolated RGBA; re-instantiable prop",
        "sourceName": SOURCE_FILE, "sha256": SOURCE_SHA, "width": 2172, "height": 724,
        "alpha": "RGBA", "transparent": True,
        "tags": ["arrow", "single", "red feathers", "aged wood", "iron arrowhead", "warfare", "projectile", "foreground", "instancing", "2.5d", "ramayana", "lanka"],
        "provenance": "User-authorized original generated arrow image; transferred via exact-GitHub-SHA and verified byte-identical on worker",
    }
    catalog = imgroot / "_library" / "lanka-foreground-arrow-instances-v1.json"
    catalog.parent.mkdir(parents=True, exist_ok=True)
    contents = {"format": "LANKA_PREMIUM_REUSABLE_PROPS_V1", "assets": [record],
                "masterSourceCount": 1, "instancesAreIndependentFromSourceArt": True}
    if catalog.exists():
        old = json.loads(catalog.read_text(encoding="utf-8"))
        if old != contents:
            raise FileExistsError("Refusing to overwrite a different registered premium catalog")
    else:
        staging = catalog.with_suffix(".tmp")
        staging.write_text(json.dumps(contents, indent=2) + "\n", encoding="utf-8")
        os.replace(staging, catalog)
    return canonical, record


def camera(t: float):
    u = t / SECONDS
    return (Z_END * u,
            .32 * math.sin(2 * math.pi * u * 1.55) - .11 + .19 * u,
            .21 * math.cos(2 * math.pi * u * 1.20) - .14 * u)


def camera_at_z(z: float):
    return camera(SECONDS * z / Z_END)


def build_instances() -> list[dict]:
    rng = random.Random(SEED)
    out = []
    for i in range(INSTANCE_COUNT):
        band = i % 6
        zz = 1.1 + 18.0 * ((i + .20 * rng.random()) / INSTANCE_COUNT)
        _, cx, cy = camera_at_z(zz)
        lane = i % 4
        if lane == 0:
            xx = cx + rng.uniform(1.35, 2.55)
            yy = cy + rng.uniform(-1.28, 1.1)
        elif lane == 1:
            xx = cx - rng.uniform(1.3, 2.4)
            yy = cy + rng.uniform(-.98, 1.3)
        elif lane == 2:
            xx = cx + rng.uniform(-1.95, 1.85)
            yy = cy + rng.choice((-1, 1)) * rng.uniform(.77, 1.42)
        else:
            xx = cx + rng.uniform(-1.8, 1.8)
            yy = cy + rng.choice((-1, 1)) * rng.uniform(.76, 1.45)
        size = rng.choices([1.1, 1.7, 2.45, 3.4], [.27, .37, .27, .09])[0] * rng.uniform(.87, 1.13)
        angle = rng.uniform(-27, 28) if i % 7 else rng.choice([-142, -125, 130, 145])
        theta = math.radians(angle)
        rx = .54 * size * abs(math.cos(theta)) + .23 * size * abs(math.sin(theta)) + .13
        ry = .54 * size * abs(math.sin(theta)) + .23 * size * abs(math.cos(theta)) + .13
        if abs(xx - cx) < rx and abs(yy - cy) < ry:
            if rx - abs(xx-cx) < ry - abs(yy-cy):
                xx = cx + math.copysign(rx+.14, xx-cx or 1)
            else:
                yy = cy + math.copysign(ry+.14, yy-cy or 1)
        out.append({
            "id": f"arrow-instance-{i+1:03}",
            "sourceAsset": "lanka.premium.arrow-single-07-dark-iron-crimson-feathers-high-detail",
            "sourcePath": str(Path("images") / ASSET_REL).replace("\\", "/"),
            "depthBand": f"volley-band-{band+1}", "worldX": round(xx,5),
            "worldY": round(yy,5), "worldZ": round(zz,5),
            "worldLength": round(size,5), "rotationDegrees": round(angle,3),
            "flipX": bool(i%7==0), "opacity": round(rng.uniform(.75,1.0),3),
            "travelVelocityX": round(rng.uniform(-.014,.014),5),
            "travelVelocityY": round(rng.uniform(-.012,.012),5),
        })
    return out


def backdrop() -> Image.Image:
    out = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    for y in range(HEIGHT):
        v = y / HEIGHT
        glow = math.exp(-((v-.55)/.34)**2)
        # RGB warm dusty war atmosphere, purely a final far matte.
        out[y, :, 0] = int(37 + 96 * glow + 31 * v)
        out[y, :, 1] = int(25 + 51 * glow + 20 * v)
        out[y, :, 2] = int(24 + 36 * glow + 12 * v)
    rng = np.random.default_rng(1273)
    noise = rng.normal(0, 1.8, (HEIGHT, WIDTH, 1))
    out = np.clip(out.astype("float32") + noise, 0, 255).astype("uint8")
    frame = Image.fromarray(out, mode="RGB")
    fog = Image.new("RGBA", (WIDTH,HEIGHT), (0,0,0,0))
    d = ImageDraw.Draw(fog, "RGBA")
    for _ in range(28):
        x = int(rng.integers(-60, WIDTH+60))
        y = int(rng.integers(170,650))
        rad = int(rng.integers(40,210))
        d.ellipse((x-rad,y-rad//3,x+rad,y+rad//3),fill=(150,120,100,int(rng.integers(8,34))))
    fog = fog.filter(ImageFilter.GaussianBlur(24))
    frame.paste(fog, (0,0),fog)
    return frame


def prepared_source(path: Path) -> Image.Image:
    with Image.open(path) as im:
        rgba = im.convert("RGBA")
        rgba = rgba.crop(rgba.getchannel("A").getbbox())
        rgba.thumbnail((1100,500), Image.Resampling.LANCZOS)
    return rgba


def composite(frame: Image.Image, source: Image.Image, entry: dict,
              t: float, z: float, cx: float, cy: float) -> bool:
    depth = entry["worldZ"] - z
    if depth < .08:
        return False
    wx = entry["worldX"] + entry["travelVelocityX"] * t
    wy = entry["worldY"] + entry["travelVelocityY"] * t
    x = WIDTH/2 + (wx - cx) * FOCAL / depth
    y = HEIGHT/2 - (wy - cy) * FOCAL / depth
    projected = FOCAL * entry["worldLength"] / depth
    if projected < 10:
        return False
    if x-projected > WIDTH+200 or x+projected < -200 or y-projected > HEIGHT+200 or y+projected < -200:
        return False
    projected = int(min(projected, 3800))
    h = max(5,int(projected * source.height/source.width))
    if projected > 4400 or h > 4200:
        return False
    sprite = source.resize((max(8,projected),h),resample=Image.Resampling.BILINEAR)
    if entry["flipX"]:
        sprite = sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if entry["rotationDegrees"]:
        sprite = sprite.rotate(entry["rotationDegrees"], Image.Resampling.BILINEAR, expand=True)
    x0 = round(x-sprite.width/2)
    y0 = round(y-sprite.height/2)
    if x0 >= WIDTH or y0 >= HEIGHT or x0+sprite.width <= 0 or y0+sprite.height <= 0:
        return False
    haze = min(.38,max(0,depth-1)*.024)
    alpha_multiplier = entry["opacity"]*(1-haze)
    if alpha_multiplier < 1:
        lut = [round(i*alpha_multiplier) for i in range(256)]
        sprite.putalpha(sprite.getchannel("A").point(lut))
    # Paste independently clipped alpha sprite into the projected window.
    frame.paste(sprite,(x0,y0),sprite)
    return True


def render_arrow_volley(media_root: Path) -> dict:
    media_root = media_root.resolve()
    outdir = media_root/"videos"
    outdir.mkdir(parents=True,exist_ok=True)
    out = outdir/OUTPUT_NAME
    scene_dir = media_root/"scene-plans"
    scene_dir.mkdir(parents=True,exist_ok=True)
    scene_path = scene_dir/SCENE_NAME
    lock = out.with_suffix(".lock")
    if out.exists() or scene_path.exists():
        raise FileExistsError("Immutable premium-arrow Windows render already exists")
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    try:
        src, asset = register_arrow(media_root)
        instances = build_instances()
        if len(instances)!=100 or len({a["id"] for a in instances})!=100 or len({a["sourceAsset"] for a in instances})!=1:
            raise RuntimeError("Bad independent-prop scene manifest")
        manifest = {
            "schema":FORMAT, "majorLayer":"foreground-chaos", "sourceArt":asset,
            "output":str(out.relative_to(media_root)), "instanceCount":100,
            "allInstancesShareSource":True,"depthBands":6,"resolution":[WIDTH,HEIGHT],
            "fps":FPS,"seconds":SECONDS,"seed":SEED,
            "camera":{"type":"continuous-XY-Z","ZEnd":Z_END,"noPerLayerRecenter":True,
                      "2dCutoutNot3dMesh":True},"instances":instances,
        }
        original=prepared_source(src)
        background=backdrop()
        with tempfile.TemporaryDirectory(prefix=".lanka-arrow-premium-",dir=outdir) as tmp:
            tmppath=Path(tmp)/OUTPUT_NAME
            tempjson=Path(tmp)/SCENE_NAME
            tempjson.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
            cmd=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
                "-f","rawvideo","-pixel_format","rgb24","-video_size",
                f"{WIDTH}x{HEIGHT}","-framerate",str(FPS),"-i","pipe:0","-an",
                "-c:v","libx264","-preset","ultrafast","-crf","19","-pix_fmt","yuv420p",
                "-movflags","+faststart",str(tmppath)]
            worker=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            sampletimes={1,50,110,170,215}
            counts={}
            try:
                ordered=sorted(instances,key=lambda e:-e["worldZ"])
                for i in range(FPS*SECONDS):
                    t=i/FPS
                    z,cx,cy=camera(t)
                    image=background.copy()
                    visible=0
                    for item in ordered:
                        visible+=bool(composite(image,original,item,t,z,cx,cy))
                    if i in sampletimes:
                        counts[str(i)]=visible
                    worker.stdin.write(image.tobytes())
                worker.stdin.close()
                worker.stdin=None
                _,stderr=worker.communicate(timeout=120)
                if worker.returncode:
                    raise RuntimeError("FFmpeg render failed: "+stderr.decode(errors="replace")[-700:])
            except Exception:
                if worker.poll() is None:worker.kill()
                worker.communicate()
                raise
            verify=subprocess.run(["ffprobe","-v","error","-show_entries",
                "stream=width,height,r_frame_rate,nb_frames,codec_name:format=duration",
                "-of","json",str(tmppath)],capture_output=True,text=True,check=True,timeout=30)
            meta=json.loads(verify.stdout)
            s=meta["streams"][0]
            if (s["width"],s["height"])!=(WIDTH,HEIGHT) or s["r_frame_rate"]!="24/1" or abs(float(meta["format"]["duration"])-SECONDS)>.02:
                raise RuntimeError("Incorrect output metadata")
            result={"format":FORMAT,"relativePath":str(out.relative_to(media_root)),
                "width":WIDTH,"height":HEIGHT,"durationSeconds":SECONDS,"fps":FPS,
                "frames":FPS*SECONDS,"codec":s["codec_name"],"bytes":tmppath.stat().st_size,
                "sha256":digest(tmppath),"instanceCount":len(instances),
                "sourceSHA256":SOURCE_SHA,"sourceImage":str(ASSET_REL).replace("\\","/"),
                "sampleVisibleInstances":counts,"sceneManifest":str(scene_path.relative_to(media_root)),
                "catalog":"images/_library/lanka-foreground-arrow-instances-v1.json",
                "audio":"none","onWindowsWorker":True,
                "camera":"continuous forward-Z with global XY, never per-layer recenter"}
            os.replace(tmppath,out)
            os.replace(tempjson,scene_path)
            return result
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r1/render")
def render_lanka_premium_arrow_volley_r1():
    try:
        return render_arrow_volley(Path(os.getenv("MEDIA_ROOT","/app/generated")))
    except FileExistsError as exc:
        raise HTTPException(status_code=409,detail=str(exc)) from exc
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc