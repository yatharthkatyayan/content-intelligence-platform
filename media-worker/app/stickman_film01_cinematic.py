"""Original Film01 P05 cinematic SVG shot-chunk assembly, strictly internal.

60 fixed 2-second chunks encode 2880 native 1080x1920 @24fps frames.
One serialized *explicit* render-next call advances precisely one resumable
unit. All intermediate media is isolated from the anime DB queue. We do not
conflate this silent storyboard cut with a scored/mastered final 2m film.

No arbitrary caller paths/URLs/scripts, external models or paid services.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from threading import Lock
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from fastapi import HTTPException

BASE = os.environ.get("STICKMAN_RENDERER_BASE_URL", "http://stickman-renderer:8095").rstrip("/")
FRAME_ROOT = "stickman-film01-cinematic-frames-v1"
PART_ROOT = "stickman-film01-cinematic-segments-v1"
SILENT_NAME = "stickman-film01-cinematic-silent-internal-v1.mp4"
TOTAL_CHUNKS = 60
FRAMES_PER_CHUNK = 48
CHUNK_SECONDS = 2.0
WIDTH = 1080
HEIGHT = 1920
FPS = 24
LOCK = Lock()
_ROOT = Path(os.environ.get("MEDIA_ROOT", "/app/generated"))

def _read_sidecar(method: str, route: str, payload: bytes | None = None, limit: int = 740000) -> dict:
    req = Request(BASE + route, data=payload, method=method,
                  headers={"content-type": "application/json"})
    try:
        with urlopen(req, timeout=150 if payload is not None else 35) as res:
            data = res.read(limit + 1)
    except (URLError, HTTPError, TimeoutError, OSError, ValueError) as exc:
        raise HTTPException(status_code=503,detail="Local original vector sidecar failed: "+str(exc)[:190]) from exc
    if len(data) > limit:
        raise HTTPException(status_code=502, detail="Bounded Film01 renderer output too large")
    try:
        obj = json.loads(data)
    except ValueError as exc:
        raise HTTPException(status_code=502,detail="Invalid Film01 sidecar JSON") from exc
    if not isinstance(obj, dict):
        raise HTTPException(status_code=502,detail="Film01 original sidecar must return map")
    return obj

def storyboard_preview() -> dict:
    data = _read_sidecar(
        "GET", "/api/v1/stickman/film01/cinematic-v1/storyboard-preview", limit=740000
    )
    if (data.get("filmId"),data.get("totalFilmFrames"),data.get("shotCount")) != (
        "original.stickman.mirror-took-my-life.01",2880,18
    ):
        raise HTTPException(status_code=502,detail="Foreign narrative storyboard")
    if any(data.get(k) is not False for k in ("inFrameText","productionReady","fullFilmRendered")):
        raise HTTPException(status_code=502,detail="Storyboard falsely claims approval")
    shots = data.get("previews")
    if not isinstance(shots,list) or len(shots)!=6:
        raise HTTPException(status_code=502,detail="Film01 storyboard must return six fixed frames")
    for i, item in enumerate(shots):
        if (item.get("frame"),item.get("width"),item.get("height"),item.get("mimeType")) != (
            [36,410,817,1620,2125,2440][i],270,480,"image/png"
        ):
            raise HTTPException(status_code=502,detail="Invalid Film01 storyboard preview frame")
        if not isinstance(item.get("base64Data"),str) or len(item["base64Data"])>130000:
            raise HTTPException(status_code=502,detail="Unsafe preview artwork payload")
    return data

def _chunk_file(index: int, root: Path) -> Path:
    if not type(index) is int or not 0<=index<TOTAL_CHUNKS:
        raise ValueError("Film01 chunk index outside controlled range")
    return root / "videos" / PART_ROOT / ("part-"+str(index).zfill(3)+".mp4")

def _ffprobe(path: Path, duration: float) -> dict:
    task = subprocess.run(
        ["ffprobe","-v","error","-show_entries",
         "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames",
         "-of","json",str(path)],
        check=True,capture_output=True,text=True,timeout=30
    )
    doc=json.loads(task.stdout)
    stream=next((s for s in doc.get("streams",[]) if s.get("codec_type")=="video"),{})
    if (stream.get("codec_name"),stream.get("width"),stream.get("height"),stream.get("avg_frame_rate")) != (
            "h264",WIDTH,HEIGHT,"24/1"):
        raise RuntimeError("Original Film01 segment not native 1080x1920/24 h264")
    measured=float(doc["format"]["duration"])
    if abs(measured-duration)>.06:
        raise RuntimeError("Original Film01 segment duration invalid")
    if any(s.get("codec_type")=="audio" for s in doc.get("streams",[])):
        raise RuntimeError("Original Film01 silent intermediate contains unapproved audio")
    return {"durationSeconds":measured,"sizeBytes":path.stat().st_size,
            "sha256":sha256(path.read_bytes()).hexdigest()}

def _verify_frame_dir(folder: Path,index:int) -> None:
    actual=sorted(folder.iterdir())
    expected=["frame-"+str(i).zfill(3)+".png" for i in range(FRAMES_PER_CHUNK)]
    if [f.name for f in actual]!=expected:
        raise RuntimeError("Film01 sidecar chunk not complete")
    for f in actual:
        header=f.read_bytes()[:24]
        if (len(header)!=24 or header[:8]!=b"\x89PNG\r\n\x1a\n" or
            int.from_bytes(header[16:20],"big")!=WIDTH or
            int.from_bytes(header[20:24],"big")!=HEIGHT or f.stat().st_size<8500):
            raise RuntimeError("Original Film01 native SVG frame invalid")

def _render_node_chunk(index: int, root: Path) -> Path:
    out=_read_sidecar(
        "POST","/api/v1/stickman/film01/cinematic-v1/render-chunk",
        json.dumps({"chunkIndex":index},separators=(",",":")).encode("utf-8"),
        limit=10000
    )
    expected_dir="generated/"+FRAME_ROOT+"/chunk-"+str(index).zfill(3)
    required=(out.get("chunkIndex"),out.get("frameStart"),out.get("frameEndExclusive"),
              out.get("frameCount"),out.get("fps"),out.get("width"),out.get("height"),
              out.get("durationSeconds"),out.get("relativeFrameDir"),out.get("renderer"))
    canonical=(index,index*FRAMES_PER_CHUNK,(index+1)*FRAMES_PER_CHUNK,
               FRAMES_PER_CHUNK,24,WIDTH,HEIGHT,CHUNK_SECONDS,expected_dir,
               "ORIGINAL_RESVG_CINEMATIC_FILM01")
    if required!=canonical:
        raise HTTPException(status_code=502,detail="Untrusted or incomplete native SVG chunk metadata")
    if any(out.get(key) is not False for key in ("inFrameText","productionReady","fullFilmRendered")):
        raise HTTPException(status_code=502,detail="Film01 intermediate misidentified as published")
    if any(not re.fullmatch("[a-f0-9]{64}",str(out.get(key,""))) for key in
           ["firstFrameSha256","lastFrameSha256"]):
        raise HTTPException(status_code=502,detail="Missing per-chunk source evidence")
    fingerprint=str(out.get("sourceFingerprint",""))
    if not re.fullmatch("[a-f0-9]{64}",fingerprint):
        raise HTTPException(status_code=502,detail="Missing exact renderer/plan/source fingerprint")
    source_manifest=root/"videos"/PART_ROOT/"source-fingerprint-v1.json"
    if source_manifest.exists():
        prior=json.loads(source_manifest.read_text(encoding="utf-8"))
        if prior.get("sourceFingerprint")!=fingerprint:
            raise HTTPException(status_code=409,detail="Renderer or story changed mid-film; preserve old parts and stop")
    else:
        if index!=0:
            raise HTTPException(status_code=409,detail="No authoritative first-segment source fingerprint")
        source_manifest.parent.mkdir(parents=True,exist_ok=True)
        with source_manifest.open("x",encoding="utf-8") as sink:
            json.dump({"filmId":"original.stickman.mirror-took-my-life.01",
                       "sourceFingerprint":fingerprint,
                       "nativeResolution":[WIDTH,HEIGHT],"fps":24},sink)
    folder=root/FRAME_ROOT/("chunk-"+str(index).zfill(3))
    if folder.resolve().parent!=(root/FRAME_ROOT).resolve():
        raise HTTPException(status_code=502,detail="Unsafe native frame folder")
    _verify_frame_dir(folder,index)
    return folder

def _segments(root: Path) -> list[Path]:
    return [_chunk_file(i,root) for i in range(TOTAL_CHUNKS)]

def status(root: Path | None=None) -> dict:
    root=Path(root or _ROOT)
    files=_segments(root)
    present=[i for i,f in enumerate(files) if f.is_file()]
    if present != list(range(len(present))):
        raise RuntimeError("Film01 chunk checkpoint is not prefix contiguous")
    if present and not (root/"videos"/PART_ROOT/"source-fingerprint-v1.json").exists():
        raise RuntimeError("Cannot trust existing Film01 parts without source manifest")
    # Remaining in-progress state is never advertised as completed.
    return {
        "filmId":"original.stickman.mirror-took-my-life.01",
        "stage":"SILENT_STORYBOARD_INTERMEDIATE",
        "state":"VIDEO_SEGMENTS_COMPLETE" if len(present)==TOTAL_CHUNKS else "PARTIAL",
        "segmentsCompleted":len(present),
        "segmentsTotal":TOTAL_CHUNKS,
        "totalFrames":2880,
        "completedSeconds":len(present)*2,
        "nextSegment":len(present) if len(present)<TOTAL_CHUNKS else None,
        "finalFilmRendered":False,"audioMastered":False,"productionReady":False,
        "outputFolder":"generated/videos/"+PART_ROOT
    }

def render_next(root:Path|None=None) -> dict:
    if not LOCK.acquire(blocking=False):
        raise HTTPException(status_code=409,detail="Film01 chunk renderer already processing")
    try:
        root=Path(root or _ROOT)
        before=status(root)
        index=before["nextSegment"]
        if index is None:
            return {"status":"ALL_SEGMENTS_ALREADY_PRESENT",**before}
        folder=root/"videos"/PART_ROOT
        folder.mkdir(parents=True,exist_ok=True)
        target=_chunk_file(index,root)
        if target.exists():
            raise RuntimeError("Existing intermediate segment not reflected by checkpoint")
        source=_render_node_chunk(index,root)
        with tempfile.TemporaryDirectory(prefix="film01-encode-",dir=folder) as temp:
            draft=Path(temp)/target.name
            subprocess.run(
                ["ffmpeg","-hide_banner","-loglevel","error","-y",
                 "-framerate","24","-start_number","0",
                 "-i",str(source/"frame-%03d.png"),
                 "-frames:v",str(FRAMES_PER_CHUNK),
                 "-c:v","libx264","-preset","veryfast","-crf","17",
                 "-g","48","-keyint_min","48","-sc_threshold","0",
                 "-pix_fmt","yuv420p","-movflags","+faststart",
                 str(draft)],
                check=True,capture_output=True,timeout=90
            )
            quality=_ffprobe(draft,CHUNK_SECONDS)
            # Verify all existing prefix segments before incremental promotion.
            if target.exists():
                raise RuntimeError("Another owner already encoded this segment")
            draft.rename(target)
        # Safe to free temporary bitmap frames only after persistent MP4 verified.
        shutil.rmtree(source)
        return {"status":"ONE_CINEMATIC_SEGMENT_RENDERED","segmentIndex":index,
                "segmentFile":"generated/videos/"+PART_ROOT+"/"+target.name,
                **quality,**status(root)}
    finally:
        LOCK.release()

def assemble_internal_silent(root:Path|None=None) ->dict:
    if not LOCK.acquire(blocking=False):
        raise HTTPException(status_code=409,detail="Film01 renderer busy")
    try:
        root=Path(root or _ROOT)
        cp=status(root)
        if cp["segmentsCompleted"]!=TOTAL_CHUNKS:
            raise HTTPException(status_code=409,detail="Cannot assemble incomplete Film01 shots")
        target=root/"videos"/SILENT_NAME
        if target.exists():
            return {"status":"ALREADY_PRESENT","outputPath":"generated/videos/"+SILENT_NAME,
                    **_ffprobe(target,120.0),
                    "audioMastered":False,"productionReady":False}
        segments=_segments(root)
        for f in segments:_ffprobe(f,CHUNK_SECONDS)
        with tempfile.TemporaryDirectory(prefix="film01-stitch-",dir=root/"videos") as td:
            directory=Path(td)
            listfile=directory/"input.txt"
            listfile.write_text("".join("file '"+str(p)+"'\n" for p in segments),encoding="utf-8")
            draft=directory/SILENT_NAME
            subprocess.run(
                ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat",
                 "-safe","0","-i",str(listfile),"-c","copy",
                 "-movflags","+faststart",str(draft)],
                check=True,capture_output=True,timeout=150
            )
            meta=_ffprobe(draft,120)
            draft.rename(target)
        return {"status":"RENDERED_SILENT_INTERNAL_ONLY",
                "outputPath":"generated/videos/"+SILENT_NAME,
                **meta,"audioMastered":False,"productionReady":False}
    finally:
        LOCK.release()
