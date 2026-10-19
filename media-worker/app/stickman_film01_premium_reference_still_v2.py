"""Film01 original 2.5D V2 STILL — local Windows CPU worker.

One native resvg source-master and a reproducible Pillow/Numpy lighting/material
pass. No uploaded reference pixels, external image models, paid GPU or MP4.
The V1 still stays immutable. V2 output and its manifest are immutable.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fastapi import HTTPException

DIR = "generated/images/"
STEM = "stickman-film01-premium-reference-still-v2"
BASE = os.getenv("STICKMAN_RENDERER_BASE_URL", "http://stickman-renderer:8095").rstrip("/")
ROUTE = "/api/v1/stickman/film01/premium-reference-still-v2/render"
W, H = 1080, 1920
SVG = STEM + ".svg"
BASE_PNG = STEM + "-base.png"
FINAL_PNG = STEM + ".png"
MANIFEST = STEM + "-manifest.json"
RENDERER = "VECTOR_RESVG_PLUS_CPU_MATERIAL_LIGHT_COMPOSITOR_V2"
COMPOSITOR_VERSION = "film01-v2-cinematic-cpu-20261019-a"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def _read_base_response() -> dict:
    request = Request(BASE + ROUTE, method="POST", data=b"{}",
                      headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=110) as response:
            doc = json.loads(response.read(400000))
    except (OSError, URLError, HTTPError, TimeoutError, ValueError) as error:
        raise HTTPException(status_code=503, detail="Original V2 SVG sidecar unavailable: "+str(error)[:150]) from error
    expected = {
        "svgFile": DIR + SVG, "baseFile": DIR + BASE_PNG,
        "width": W, "height": H,
        "renderer": "RESVG_ORIGINAL_V2_MATERIAL_BASE",
        "referenceImageEmbedded": False, "videoRendered": False
    }
    if not isinstance(doc, dict) or any(doc.get(k) != v for k,v in expected.items()):
        raise HTTPException(status_code=502, detail="Bad fixed V2 vector sidecar metadata")
    for key in ("svgSha256", "baseSha256"):
        if not re.fullmatch(r"[0-9a-f]{64}", str(doc.get(key, ""))):
            raise HTTPException(status_code=502, detail="V2 base hash missing")
    return doc

def _ellipse_mask(cx, cy, rx, ry, blur=0):
    shape = Image.new("L",(W,H),0)
    pen = ImageDraw.Draw(shape)
    pen.ellipse((cx-rx,cy-ry,cx+rx,cy+ry), fill=255)
    if blur:
        shape = shape.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(shape, dtype=np.float32)/255.0

def _polygons_mask(polygons, blur=0):
    shape=Image.new("L",(W,H),0)
    pen=ImageDraw.Draw(shape)
    for points in polygons:
        pen.polygon(points,fill=255)
    if blur:
        shape=shape.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(shape,dtype=np.float32)/255.0

def composite_vector_materials(base_png: bytes) -> bytes:
    """Deterministic reference-free original lighting; no other image inputs."""
    src=Image.open(io.BytesIO(base_png)).convert("RGB")
    if src.size!=(W,H):
        raise RuntimeError("V2 material base must be native 1080x1920")
    px=np.asarray(src,dtype=np.float32).copy()
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    rng=np.random.default_rng(218719)

    # Multiscale original procedural linen/grain; masked by reusable cloth parts.
    hero_fabric=_polygons_mask([
        [(-28,744),(48,652),(187,553),(337,610),(409,722),(459,1208),(354,1460),(0,1435)],
        [(351,750),(414,748),(465,842),(503,1134),(548,1329),(489,1432),(423,1184)]
    ],9)
    reflected_fabric=_polygons_mask([
        [(599,773),(696,709),(858,701),(983,733),(1075,864),(1090,1213),(538,1211)],
        [(599,829),(663,756),(722,811),(700,956),(645,1142),(539,1163)]
    ],8)
    # Avoid contaminating matte heads/eyes with cloth grain.
    for cx,cy,r in ((317,468,197),(796,533,145)):
        head=_ellipse_mask(cx,cy,r,r,2)
        hero_fabric*=1-head
        reflected_fabric*=1-head
    texture=np.zeros((H,W),dtype=np.float32)
    for shape,amplitude in [((120,68),.85),((440,248),.57),((H,W),.27)]:
        coarse=np.uint8(rng.integers(0,256,size=shape, dtype=np.uint8))
        smooth=np.asarray(Image.fromarray(coarse).resize((W,H),Image.Resampling.BILINEAR),dtype=np.float32)
        texture+=(smooth-127.5)*amplitude
    fibre=np.sin(xx*.35+yy*.06)*np.cos(yy*.46-xx*.02)
    cloth=(hero_fabric*.65+reflected_fabric*.78)
    px+=((texture*0.050 + fibre*1.5)*cloth)[...,None]
    # Irregular pleat light/shadow, directional along body volume.
    pleats=(np.sin((yy-xx*.12)*.016)+.42*np.sin((yy+xx*.40)*.045))*.5
    pleats=np.clip(pleats,-1,1)*cloth
    px+=pleats[...,None]*np.array([8.5,7.3,10.9],dtype=np.float32)

    # Matte rounded character form: add very subtle indirect highlights, not glossy patches.
    hero_head=_ellipse_mask(317,468,190,190,2)
    double_head=_ellipse_mask(797,534,137,137,2)
    light_hero=np.exp(-(((xx-236)/220)**2+((yy-337)/290)**2)*1.2)
    light_double=np.exp(-(((xx-888)/177)**2+((yy-441)/210)**2)*1.5)
    px += (hero_head*light_hero*13)[...,None]*np.array([1.1,.68,.40],dtype=np.float32)
    px += (double_head*light_double*11)[...,None]*np.array([.48,.66,1.15],dtype=np.float32)

    # Contact shadow and ambient occlusion: hairline along hood/neck, planted wrist/basin.
    shadow_specs=[(307,657,161,44,16,.13),(525,1361,112,26,10,.15),
                  (779,711,142,39,16,.16),(612,1057,52,67,11,.13),
                  (779,1381,196,34,13,.12)]
    for cx,cy,rx,ry,blur,strength in shadow_specs:
        mask=_ellipse_mask(cx,cy,rx,ry,blur)
        px*=(1-mask[...,None]*strength)

    # Physically motivated orange lamp glow in room; cool mirror bounce on double and right side.
    warm=np.exp(-(((xx-40)/560)**2+((yy-199)/760)**2))
    cool=np.exp(-(((xx-1092)/540)**2+((yy-638)/960)**2))
    px += warm[...,None]*np.array([12.2,4.7,1.2],dtype=np.float32)
    px += cool[...,None]*np.array([1.2,3.6,12.5],dtype=np.float32)

    # Light pools / soft halo at glass edges; do not wash out white eyes.
    left_edge=np.exp(-((xx-502)/15)**2)*np.exp(-((yy-588)/630)**2)
    right_edge=np.exp(-((xx-1041)/20)**2)*np.exp(-((yy-574)/740)**2)
    px += left_edge[...,None]*np.array([11,8,9],dtype=np.float32)
    px += right_edge[...,None]*np.array([6,9,18],dtype=np.float32)

    # Fine atmospheric diffusion, gentle bloom sourced only from local luminance.
    interim=np.uint8(np.clip(px,0,255))
    bright=np.maximum((interim.astype(np.float32).max(axis=2)-175)/80,0)
    bloom=np.uint8(np.clip(interim.astype(np.float32)*bright[...,None],0,255))
    glow=np.asarray(Image.fromarray(bloom).filter(ImageFilter.GaussianBlur(19)),dtype=np.float32)
    px += glow*.11
    # Controlled dark cinematic vignette and original seeded film grain, preserving blacks.
    centre=((xx-W*.51)/(W*.78))**2 + ((yy-H*.43)/(H*.79))**2
    vignette=np.clip(1.035-centre*.11,.83,1.03)
    px*=vignette[...,None]
    film=rng.normal(0,.92,size=(H,W)).astype(np.float32)
    px+=film[...,None]*.55

    result=Image.fromarray(np.uint8(np.clip(px,0,255)),"RGB")
    buf=io.BytesIO()
    result.save(buf,format="PNG",compress_level=7,optimize=False)
    return buf.getvalue()

def _paths(root: Path):
    root=root.resolve()
    return root/root.__class__(SVG).name,root/root.__class__(BASE_PNG).name,root/root.__class__(FINAL_PNG).name,root/root.__class__(MANIFEST).name

def inspect(images_dir: Path) -> dict:
    svg,base,final,manifest=_paths(Path(images_dir))
    if not all(p.is_file() for p in (svg,base,final,manifest)):
        raise RuntimeError("One or more versioned V2 local still artifacts missing")
    svgb=svg.read_bytes()
    baseb=base.read_bytes()
    finalb=final.read_bytes()
    info=json.loads(manifest.read_text(encoding="utf-8"))
    if not svgb.startswith(b"<svg") or re.search(rb"<(?:image|text|foreignObject|script|use)\b",svgb,re.I):
        raise RuntimeError("V2 vector master contains non-original image/script/text")
    if not svgb.find(b'data-rig="protagonist"')>=0 or not svgb.find(b'data-rig="reflection"')>=0:
        raise RuntimeError("V2 source missing independent character rig groups")
    for blob in (baseb,finalb):
        if blob[:8]!=b"\x89PNG\r\n\x1a\n" or int.from_bytes(blob[16:20],"big")!=W or int.from_bytes(blob[20:24],"big")!=H:
            raise RuntimeError("V2 source/final pixels not native expected size")
    if info!={"version":COMPOSITOR_VERSION,"svgSha256":sha(svgb),
              "baseSha256":sha(baseb),"pngSha256":sha(finalb)}:
        raise RuntimeError("Compositor source/final manifest SHA mismatch")
    return {"status":"PRESENT","svgFile":DIR+SVG,"baseFile":DIR+BASE_PNG,"pngFile":DIR+FINAL_PNG,
            "manifestFile":DIR+MANIFEST,"width":W,"height":H,
            "svgSha256":sha(svgb),"baseSha256":sha(baseb),"pngSha256":sha(finalb),
            "svgBytes":len(svgb),"baseBytes":len(baseb),"pngBytes":len(finalb),
            "renderer":RENDERER,"sourceImageEmbedded":False,"onScreenText":False,
            "videoRendered":False,"artApproved":False,"productionReady":False}

def render(images_dir: Path) -> dict:
    node=_read_base_response()
    svg,base,final,manifest=_paths(Path(images_dir))
    svgb=svg.read_bytes()
    baseb=base.read_bytes()
    if node["svgSha256"]!=sha(svgb) or node["baseSha256"]!=sha(baseb):
        raise RuntimeError("Untrusted vector source/base mismatch")
    if final.exists() or manifest.exists():
        return {"status":"ALREADY_PRESENT",**inspect(images_dir)}
    png=composite_vector_materials(baseb)
    checksum=sha(png)
    info={"version":COMPOSITOR_VERSION,"svgSha256":sha(svgb),
          "baseSha256":sha(baseb),"pngSha256":checksum}
    # New version is written only once. Do not overwrite rejected V1 or any V2.
    with final.open("xb") as out:
        out.write(png)
    with manifest.open("x",encoding="utf-8") as out:
        json.dump(info,out,sort_keys=True)
    return {**inspect(images_dir), "status":"RENDERED"}

def preview(images_dir: Path) -> dict:
    result=inspect(images_dir)
    png=Image.open(Path(images_dir)/FINAL_PNG).convert("RGB")
    thumb=png.resize((270,480),Image.Resampling.LANCZOS)
    out=io.BytesIO()
    thumb.save(out,format="PNG",compress_level=7)
    encoded=base64.b64encode(out.getvalue()).decode("ascii")
    if len(encoded)>320000:
        raise RuntimeError("V2 preview too large")
    return {"filmId":"original.stickman.mirror-took-my-life.01","mimeType":"image/png",
            "width":270,"height":480,"previewBase64":encoded,
            "pngSha256":result["pngSha256"],"videoRendered":False,"artApproved":False}
