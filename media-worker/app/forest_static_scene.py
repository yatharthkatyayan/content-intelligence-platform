"""Windows-hosted static SVG forest composition via installed local vector renderer.

No new video, no caller-supplied paths, no arbitrary SVG, no asset movement.
SVG masters are immutable and already SHA-checked in the Windows scene pack.
"""
from __future__ import annotations
import json
import os
import io
import base64
import hashlib
from PIL import Image
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fastapi import APIRouter, HTTPException

from .forest_svg_scene_pack import status as forest_assets_status

router = APIRouter()
BASE = "http://stickman-renderer:8095"
ROUTE = "/api/v1/stickman/scene-packs/forest-approach-b-static-v1"

def _worker_call(method: str, suffix: str) -> dict:
    if method not in ("POST", "GET") or suffix not in ("/render", "/inspect"):
        raise RuntimeError("Unallowlisted static forest vector action")
    base=os.getenv("STICKMAN_RENDERER_BASE_URL", BASE).rstrip("/")
    data=b"{}" if method=="POST" else None
    request=Request(base+ROUTE+suffix,data=data,method=method,
                    headers={"Content-Type":"application/json"})
    try:
        with urlopen(request, timeout=120 if method=="POST" else 30) as response:
            if response.status!=200:
                raise RuntimeError("Static renderer HTTP status "+str(response.status))
            data=response.read(300000)
    except HTTPError as ex:
        raise HTTPException(status_code=502,detail="Windows vector renderer failed: "+
                            ex.read(600).decode("utf8","replace")) from ex
    except (URLError,TimeoutError) as ex:
        raise HTTPException(status_code=503,detail="Windows vector renderer unavailable") from ex
    try:
        out=json.loads(data)
    except json.JSONDecodeError as ex:
        raise HTTPException(status_code=502,detail="Vector renderer returned malformed JSON") from ex
    if out.get("status") not in ("READY","NOT_READY"):
        raise HTTPException(status_code=502,detail="Invalid Windows static image receipt")
    return out

@router.post("/api/v1/media/scene-packs/forest-approach-b-static-v1/render")
def render_static():
    root=Path(os.getenv("MEDIA_ROOT","/app/generated"))
    if forest_assets_status(root)["status"]!="READY":
        raise HTTPException(status_code=409,detail="Original seven SVG cutouts are not verified on Windows")
    return _worker_call("POST","/render")

@router.get("/api/v1/media/scene-packs/forest-approach-b-static-v1/inspect")
def inspect_static():
    """Independently hash/check saved full-res Windows files; bounded real PNG thumbnail.

    GitHub control comments truncate large base64 PNG responses. JPEG is for
    inspection only and does not change the actual full-size PNG or vector SVG.
    """
    root=Path(os.getenv("MEDIA_ROOT","/app/generated")).resolve()
    if forest_assets_status(root)["status"]!="READY":
        raise HTTPException(status_code=409,detail="Original seven SVG cutouts are not verified on Windows")
    preview=root/"images/scene-packs/pastoral-forest/approach-b-v1/preview"
    name="forest-approach-b-fixed-depth-opening-windows-v1"
    try:
        recorded=json.loads((preview/(name+".json")).read_text("utf8"))
        expect={Path(item["relativePath"]).name:item["sha256"]
                for item in recorded.get("outputs",[])}
        if set(expect)!={name+".svg",name+".png"}:
            raise ValueError("Incomplete immutable still receipt")
        checks=[]
        for suffix in (".svg",".png",".json"):
            path=preview/(name+suffix)
            if path.is_symlink() or not path.is_file():
                raise ValueError("Missing/unsafe static scene file: "+path.name)
            data=path.read_bytes()
            actual=hashlib.sha256(data).hexdigest()
            if suffix!=".json" and actual!=expect[path.name]:
                raise ValueError("Windows SVG/PNG file changed after rendering: "+path.name)
            checks.append({"filename":path.name,"bytes":len(data),"sha256":actual,
                           "originalReceiptHashMatches":suffix==".json" or actual==expect[path.name]})
        png=(preview/(name+".png")).read_bytes()
        with Image.open(io.BytesIO(png)) as image:
            image.load()
            if image.size!=(1672,941) or image.format!="PNG":
                raise ValueError("Windows PNG format or geometry mismatch")
            rgb=image.convert("RGB")
            extrema=rgb.getextrema()
            if all((high-low)<16 for low,high in extrema):
                raise ValueError("Empty or near-flat Windows forest scene")
            rgb.thumbnail((400,225),Image.Resampling.LANCZOS)
            for quality in (63,52,42):
                buff=io.BytesIO()
                rgb.save(buff,format="JPEG",quality=quality,optimize=True)
                thumb=buff.getvalue()
                if len(thumb)<=26000:break
            if len(thumb)>26000:
                raise ValueError("Unable to encode bounded inspection thumbnail")
        return {"status":"READY","sceneId":name,"sourceMasterCount":7,
                "worldPropCount":10,"width":1672,"height":941,
                "files":checks,"fullSvgAndPngHashesVerified":True,
                "previewWidth":rgb.width,"previewHeight":rgb.height,
                "previewMimeType":"image/jpeg",
                "previewBase64":base64.b64encode(thumb).decode("ascii"),
                "videoRendered":False,"creativeApproved":False}
    except (ValueError,OSError,KeyError,Image.UnidentifiedImageError) as ex:
        raise HTTPException(status_code=400,detail="Windows scene inspection failed: "+str(ex)) from ex
