"""Windows media worker orchestration and read-only cutout-source image QA."""
from __future__ import annotations
import base64
import hashlib
import io
import json
import os
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import URLError,HTTPError

from fastapi import APIRouter,HTTPException
from PIL import Image
from .forest_png_scene_assets import verify_installed
from .forest_svg_scene_pack import status as verify_svg_pack

router=APIRouter()
ROOT_REL=Path("images/scene-packs/pastoral-forest/approach-b-png-v1/preview")
PREFIX="forest-approach-b-cutout-only-windows-v1"

def media_root()->Path:
    return Path(os.getenv("MEDIA_ROOT","/app/generated")).resolve()

def preflight()->None:
    if verify_installed(media_root())["status"]!="READY":
        raise HTTPException(status_code=409,detail="Nine exact original PNG sources not installed on Windows")
    if verify_svg_pack(media_root())["status"]!="READY":
        raise HTTPException(status_code=409,detail="Seven original vector SVGs not installed on Windows")

@router.post("/api/v1/media/forest-png-svg-compare-v1/render")
def render():
    preflight()
    addr=os.getenv("STICKMAN_RENDERER_BASE_URL","http://stickman-renderer:8095").rstrip("/")
    request=Request(addr+"/api/v1/stickman/scene-packs/forest-png-svg-compare-v1/render",
                    data=b"{}",method="POST",headers={"Content-Type":"application/json"})
    try:
        with urlopen(request,timeout=180) as resp:
            data=resp.read(40000)
            if resp.status!=200:
                raise ValueError("Vector renderer rejected fixed forest comparison")
    except HTTPError as e:
        raise HTTPException(status_code=502,detail=e.read(700).decode("utf8","replace")) from e
    except (URLError,TimeoutError) as e:
        raise HTTPException(status_code=503,detail="Windows SVG/PNG renderer unavailable") from e
    try:
        receipt=json.loads(data)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=502,detail="Invalid forest comparator receipt") from e
    if receipt.get("status")!="READY" or receipt.get("sourcePngCount")!=9 or receipt.get("staticWorldProps")!=10:
        raise HTTPException(status_code=502,detail="Unexpected forest compare output")
    return receipt

@router.get("/api/v1/media/forest-png-svg-compare-v1/inspect/{variant}")
def inspect(variant: str):
    return inspect_variant(variant,PREFIX,"FOREST_CUTOUT_ONLY_PNG_VS_SVG_V1")

@router.get("/api/v1/media/forest-png-svg-compare-v2/inspect/{variant}")
def inspect_registered(variant: str):
    return inspect_variant(variant,"forest-approach-b-alpha-registered-windows-v2",
                           "FOREST_CUTOUT_ONLY_PNG_VS_SVG_V2")

def inspect_variant(variant: str,prefix: str,schema: str):
    if variant not in ("png","svg"):
        raise HTTPException(status_code=404,detail="Unknown fixed comparison variant")
    preflight()
    folder=media_root()/ROOT_REL
    receipt_path=folder/(prefix+".json")
    image_path=folder/(prefix+"-"+variant+".png")
    try:
        if not receipt_path.is_file() or not image_path.is_file() or receipt_path.is_symlink() or image_path.is_symlink():
            raise ValueError("Windows static compare files not found")
        receipt=json.loads(receipt_path.read_text("utf8"))
        if receipt.get("schema")!=schema:
            raise ValueError("Unknown comparison receipt schema")
        record=next((v for v in receipt.get("variants",[]) if v.get("variant")==variant),None)
        if not record or record.get("filename")!=image_path.name:
            raise ValueError("Wrong comparison output")
        raw=image_path.read_bytes()
        actual=hashlib.sha256(raw).hexdigest()
        if actual!=record["sha256"] or len(raw)!=record["bytes"]:
            raise ValueError("Windows PNG SHA does not match original receipt")
        with Image.open(io.BytesIO(raw)) as image:
            image.load()
            if image.format!="PNG" or image.size!=(1672,941):
                raise ValueError("Invalid Windows comparison PNG")
            rgb=image.convert("RGB")
            bands=rgb.getextrema()
            if all(high-low<15 for low,high in bands):
                raise ValueError("Unexpectedly flat source composition")
            rgb.thumbnail((360,204),Image.Resampling.LANCZOS)
            jpeg=None
            for quality in (51,42,34,26):
                output=io.BytesIO()
                rgb.save(output,format="JPEG",quality=quality,optimize=True)
                jpeg=output.getvalue()
                if len(jpeg)<=17500:
                    break
            if jpeg is None or len(jpeg)>17500:
                raise ValueError("PNG preview too large for bounded inspection")
        return {"status":"READY","variant":variant,
                "sceneName":prefix,"width":1672,"height":941,
                "sha256":actual,"bytes":len(raw),
                "sourceCutouts":9,"fixedProps":10,"hashVerified":True,
                "skyAndGroundCutouts":True,
                "previewWidth":rgb.width,"previewHeight":rgb.height,
                "previewMimeType":"image/jpeg",
                "previewBase64":base64.b64encode(jpeg).decode("ascii"),
                "videoRendered":False,"artisticApproved":False}
    except (OSError,ValueError,KeyError,Image.UnidentifiedImageError) as e:
        raise HTTPException(status_code=400,detail="Independent Windows image QA failed: "+str(e)) from e

@router.post("/api/v1/media/forest-png-svg-compare-v2/render")
def render_registered():
    preflight()
    base=os.getenv("STICKMAN_RENDERER_BASE_URL","http://stickman-renderer:8095").rstrip("/")
    request=Request(base+"/api/v1/stickman/scene-packs/forest-png-svg-compare-v2/render",
                    data=b"{}",method="POST",headers={"Content-Type":"application/json"})
    try:
        with urlopen(request,timeout=180) as response:
            payload=response.read(40000)
            if response.status!=200:
                raise ValueError("Registered fixed forest comparison failed")
    except HTTPError as e:
        raise HTTPException(status_code=502,detail=e.read(700).decode("utf8","replace")) from e
    except (URLError,TimeoutError) as e:
        raise HTTPException(status_code=503,detail="Windows PNG registered renderer unavailable") from e
    try:
        receipt=json.loads(payload)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=502,detail="Invalid registered forest comparator response") from e
    if receipt.get("status")!="READY" or receipt.get("sourcePngCount")!=9 or \
       receipt.get("staticWorldProps")!=10 or receipt.get("alphaRegistrationCount")!=7:
        raise HTTPException(status_code=502,detail="Unexpected registered forest comparison receipt")
    return receipt
