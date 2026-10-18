"""Fixed local-only original stickman hero pose QA art bridge.

HTTP source is pinned to internal Docker service. No arbitrary filenames,
user media URLs, scripts, or cinema/video operations. All outputs are drafts.
"""
from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fastapi import HTTPException

BASE=os.environ.get("STICKMAN_RENDERER_BASE_URL","http://stickman-renderer:8095").rstrip("/")
KNOWN={
    "run":("stickman-neutral-hero-run-zombie-v0-2-r2.png",1080,1920),
    "throw":("stickman-neutral-hero-throw-v0-2-r2.png",1080,1920),
    "bus":("stickman-neutral-hero-missed-bus-v0-2-r2.png",1920,1080),
    "sheet":("stickman-neutral-hero-pose-sheet-v0-2-r2.png",1080,1920),
}
PATHS={
    "render":("POST","/api/v1/stickman/hero-art/render"),
    "inspect":("GET","/api/v1/stickman/hero-art/inspect"),
    **{f"preview-{key}":("GET",f"/api/v1/stickman/hero-art/preview-{key}") for key in KNOWN},
}


def _valid(entry:dict,key:str|None=None):
    if not isinstance(entry,dict):
        raise HTTPException(status_code=502,detail="Invalid pose inspection entry")
    reference=key or entry.get("key")
    if reference not in KNOWN:
        raise HTTPException(status_code=502,detail="Unknown returned pose key")
    filename,w,h=KNOWN[reference]
    if entry.get("filePath")!="generated/images/"+filename:
        raise HTTPException(status_code=502,detail="Unexpected local pose file")
    if (entry.get("width"),entry.get("height"))!=(w,h):
        raise HTTPException(status_code=502,detail="Unexpected static pose geometry")
    digest=entry.get("sha256")
    if (not isinstance(digest,str) or len(digest)!=64 or
            any(ch not in "0123456789abcdef" for ch in digest.lower())):
        raise HTTPException(status_code=502,detail="Missing image SHA")
    if entry.get("poseRigComplete") is not False:
        raise HTTPException(status_code=502,detail="Preview cannot claim rig approval")
    if entry.get("artworkApproval")!="DRAFT_REVIEW_ONLY":
        raise HTTPException(status_code=502,detail="Preview art approval state invalid")


def call_hero_pose(action:str)->dict:
    if action not in PATHS:
        raise ValueError("Only fixed local hero-pose render and inspection operations allowed")
    method,path=PATHS[action]
    req=Request(BASE+path,method=method,
                data=b"{}" if method=="POST" else None,
                headers={"Content-Type":"application/json"})
    try:
        with urlopen(req,timeout=150 if action=="render" else 30) as response:
            answer=json.loads(response.read(240000).decode("utf8"))
    except (URLError,HTTPError,OSError,ValueError) as exc:
        raise HTTPException(status_code=503,detail="Local pose renderer unavailable: "+str(exc)[:220]) from exc
    if not isinstance(answer,dict):
        raise HTTPException(status_code=502,detail="Invalid local pose renderer body")
    if action=="render":
        result=answer.get("files")
        if (not isinstance(result,list) or len(result)!=len(KNOWN) or
                {item.get("key") for item in result}!={*KNOWN}):
            raise HTTPException(status_code=502,detail="Not all four fixed draft frames completed")
        for item in result:
            _valid(item)
    elif action=="inspect":
        result=answer.get("files")
        if (not isinstance(result,list) or len(result)!=len(KNOWN) or
                {item.get("key") for item in result}!={*KNOWN}):
            raise HTTPException(status_code=502,detail="Pose inspection lacks expected frames")
        for item in result:
            _valid(item)
    else:
        key=action.split("-",1)[1]
        _valid(answer,key)
        preview=answer.get("previewBase64")
        if (not isinstance(preview,str) or len(preview)>165000 or
                answer.get("previewMimeType")!="image/png"):
            raise HTTPException(status_code=502,detail="Unsafe/unbounded pose review preview")
    return answer
