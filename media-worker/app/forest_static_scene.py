"""Windows-hosted static SVG forest composition via installed local vector renderer.

No new video, no caller-supplied paths, no arbitrary SVG, no asset movement.
SVG masters are immutable and already SHA-checked in the Windows scene pack.
"""
from __future__ import annotations
import json
import os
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
    root=Path(os.getenv("MEDIA_ROOT","/app/generated"))
    if forest_assets_status(root)["status"]!="READY":
        raise HTTPException(status_code=409,detail="Original seven SVG cutouts are not verified on Windows")
    return _worker_call("GET","/inspect")
