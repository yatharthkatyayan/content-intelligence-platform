"""Generic immutable covered-cut editor joining verified Windows multiplane camera flights.

A short dip-to-black conceals a scene switch when real image-backed gate coverage
is incomplete. This does NOT synthesize a physical view-through portal.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from fastapi import APIRouter, HTTPException

from .multiplane_scene_config import (
    FLIGHTS, FLIGHT_RE, _json, _sha, verify_camera_flight,
)

router = APIRouter()
FILM_RE = re.compile(r"film-[a-z0-9][a-z0-9-]{1,54}$")
WORLD_FILMS = FLIGHTS / "world-transitions"
SCHEMA = "VERIFIED_MULTIPLANE_WORLDS_COVERED_CUT_V1"


def _root(root: Path, film_id: str) -> Path:
    if not isinstance(film_id, str) or not FILM_RE.fullmatch(film_id):
        raise ValueError("Invalid immutable filmId")
    return root.resolve() / WORLD_FILMS / film_id


def _inputs(root: Path, payload: dict):
    if not isinstance(payload, dict) or set(payload) != {"filmId", "clips", "fadeFrames"}:
        raise ValueError("Expected filmId, 2..6 existing flight clips, and fadeFrames")
    out = _root(root, payload["filmId"])
    clips = payload["clips"]
    fade = payload["fadeFrames"]
    if not isinstance(clips, list) or not 2 <= len(clips) <= 6:
        raise ValueError("2..6 ordered independently rendered flights required")
    if type(fade) is not int or not 3 <= fade <= 15:
        raise ValueError("Covered transition requires fadeFrames integer 3..15")
    seen = set()
    selections = []
    for clip in clips:
        if not isinstance(clip, dict) or set(clip) != {"flightId", "startFrame", "frameCount"}:
            raise ValueError("Each clip requires exactly flightId, startFrame, frameCount")
        fid = clip["flightId"]
        if not isinstance(fid, str) or not FLIGHT_RE.fullmatch(fid) or fid in seen:
            raise ValueError("Each flight ID must be unique and safe")
        seen.add(fid)
        start, count = clip["startFrame"], clip["frameCount"]
        if type(start) is not int or type(count) is not int or start < 0 or count < fade*2+4:
            raise ValueError("Invalid frame interval or insufficient fade-safe coverage")
        # The existing flight manifest always names an immutable output under generated/videos.
        directory = root.resolve() / FLIGHTS / fid
        manifest_path, video = directory / "flight-manifest.json", directory / "camera-flight.mp4"
        if directory.is_symlink() or manifest_path.is_symlink() or video.is_symlink():
            raise ValueError("Symlinked source flights are forbidden")
        if not manifest_path.is_file() or not video.is_file():
            raise ValueError("Both existing Windows flights must have video and manifest")
        verified = verify_camera_flight(root, fid)
        if verified["status"] != "WINDOWS_CAMERA_FLIGHT_VERIFIED":
            raise ValueError("Only independently verified flights can be combined")
        raw = manifest_path.read_bytes()
        manifest = json.loads(raw)
        if start + count > manifest["frames"]:
            raise ValueError("Source clip exceeds immutable flight length")
        if _sha(video.read_bytes()) != manifest["videoSHA256"]:
            raise ValueError("Source MP4 changed")
        selections.append({
            "flightId": fid, "startFrame": start, "frameCount": count,
            "fps": manifest["fps"], "outputSize": manifest["outputSize"],
            "sourceMP4SHA256": manifest["videoSHA256"],
            "sourceFlightManifestSHA256": _sha(raw), "path": video,
        })
    fps, size = selections[0]["fps"], selections[0]["outputSize"]
    if not 8 <= fps <= 24 or size[0]*size[1] > 1280*720:
        raise ValueError("Only <=720p preview films allowed")
    if any(x["fps"] != fps or x["outputSize"] != size for x in selections):
        raise ValueError("All flights must use the same fps and native dimensions")
    if sum(x["frameCount"] for x in selections) > 600:
        raise ValueError("Film exceeds 600-frame bounded preview")
    return out, selections, fade, fps, size


def _probe(path: Path, fps: int, size: list[int], expected_frames: int) -> dict:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames:format=duration",
         "-of", "json", str(path)],
        capture_output=True, text=True, timeout=40, check=True,
    )
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    if (len(streams) != 1 or streams[0].get("codec_type") != "video"
            or streams[0].get("codec_name") != "h264"
            or [streams[0].get("width"), streams[0].get("height")] != size):
        raise ValueError("Only one valid silent H264 video stream expected")
    if int(streams[0].get("nb_frames", 0)) != expected_frames:
        raise ValueError("Joined video has incorrect frame count")
    if abs(float(data["format"]["duration"]) - expected_frames / fps) > .09:
        raise ValueError("Joined video has incorrect duration")
    return data


def _filters(clips, fps, fade):
    names = []
    parts = []
    d = fade / fps
    for i, entry in enumerate(clips):
        start = entry["startFrame"]
        count = entry["frameCount"]
        expr = (f"[{i}:v]trim=start_frame={start}:end_frame={start+count},"
                f"setpts=PTS-STARTPTS")
        if i > 0:
            expr += f",fade=t=in:st=0:d={d:.6f}"
        if i < len(clips)-1:
            expr += f",fade=t=out:st={(count-fade)/fps:.6f}:d={d:.6f}"
        expr += f",format=yuv420p[v{i}]"
        parts.append(expr)
        names.append(f"[v{i}]")
    parts.append("".join(names)+f"concat=n={len(clips)}:v=1:a=0[vout]")
    return ";".join(parts)


def render_world_transition(root: Path, payload: dict) -> dict:
    root = root.resolve()
    out, clips, fade, fps, size = _inputs(root, payload)
    if out.exists() or out.is_symlink():
        raise FileExistsError("Immutable two-world film already exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    total = sum(x["frameCount"] for x in clips)
    with tempfile.TemporaryDirectory(prefix=".world-film-", dir=out.parent) as tmp:
        stage = Path(tmp) / "result"
        stage.mkdir()
        movie = stage / "world-transition.mp4"
        cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y"]
        for clip in clips:
            cmd += ["-i", str(clip["path"])]
        cmd += ["-filter_complex", _filters(clips, fps, fade), "-map", "[vout]",
                "-an", "-r", str(fps), "-c:v", "libx264", "-preset", "ultrafast",
                "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                str(movie)]
        finished = subprocess.run(cmd, capture_output=True, text=True, timeout=360)
        if finished.returncode:
            raise RuntimeError("Windows two-world FFmpeg failed: " + finished.stderr[-700:])
        _probe(movie, fps, size, total)
        previews = []
        starts = [0]
        for clip in clips[:-1]:
            starts.append(starts[-1] + clip["frameCount"])
        sampled = sorted(set([0, total//4, max(0, starts[1]-fade),
                              starts[1], min(total-1,starts[1]+fade),
                              total-1]))
        for index in sampled:
            dest = stage / f"preview-{index:03d}.jpg"
            pick = f"select=eq(n\\,{index})"
            subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error",
                            "-i", str(movie), "-vf", pick,
                            "-vsync", "0", "-frames:v", "1", str(dest)],
                           check=True, capture_output=True, timeout=40)
            if not dest.is_file() or not dest.stat().st_size:
                raise ValueError("One sampled frame failed to decode")
            previews.append({"index": index, "timeSeconds": round(index/fps, 4),
                             "file": dest.name, "sha256": _sha(dest.read_bytes())})
        # Read/reverify original video SHA after encode: no mutating the source.
        for clip in clips:
            if _sha(clip["path"].read_bytes()) != clip["sourceMP4SHA256"]:
                raise ValueError("One verified source film changed during editing")
        sha = _sha(movie.read_bytes())
        manifest = {
            "schema": SCHEMA, "filmId": payload["filmId"],
            "transition": "DIP_TO_BLACK_COVERED_CUT_NOT_A_PROJECTED_PORTAL",
            "fadeFrames": fade, "fps": fps, "outputSize": size,
            "frames": total, "durationSeconds": total/fps,
            "videoSHA256": sha,
            "relativePath": (WORLD_FILMS/payload["filmId"]/"world-transition.mp4").as_posix(),
            "clips": [{k:v for k,v in x.items() if k!="path"} for x in clips],
            "sampledFrames": previews, "sourceVideosUnmodified": True,
            "realTimeTwoWorldVisibility": False, "ownerApproval": False,
        }
        (stage/"world-transition-manifest.json").write_bytes(_json(manifest))
        os.replace(stage, out)
    return {"status": "WINDOWS_TWO_WORLD_COVERED_CUT_READY_FOR_REVIEW",
            "filmId": payload["filmId"], "relativePath": manifest["relativePath"],
            "videoSHA256": sha, "fps": fps, "frames": total, "width": size[0],
            "height": size[1], "durationSeconds": total/fps,
            "transition": manifest["transition"],
            "sourceFlights": [x["flightId"] for x in clips],
            "sampledFrames": previews, "ownerApproval": False}


def _record(root: Path, film_id: str):
    out = _root(root, film_id)
    path = out / "world-transition-manifest.json"
    movie = out / "world-transition.mp4"
    if out.is_symlink() or path.is_symlink() or movie.is_symlink():
        raise ValueError("Invalid symlink in immutable world film")
    info = json.loads(path.read_text("utf8"))
    if info.get("schema") != SCHEMA or info.get("filmId") != film_id:
        raise ValueError("Invalid world-film manifest")
    return out, movie, info


def inspect_world_transition(root: Path, film_id: str, which: int) -> dict:
    out, movie, info = _record(root, film_id)
    if type(which) is not int or not 0 <= which < len(info["sampledFrames"]):
        raise ValueError("Preview index out of range")
    item = info["sampledFrames"][which]
    path = out / item["file"]
    raw = path.read_bytes()
    if path.is_symlink() or _sha(raw) != item["sha256"]:
        raise ValueError("Source preview hash mismatch")
    return {"status": "READY", "filmId": film_id, "sample": item,
            "videoSHA256": info["videoSHA256"],
            "sampleBase64": base64.b64encode(raw).decode("ascii"),
            "sampleMimeType": "image/jpeg"}


def verify_world_transition(root: Path, film_id: str) -> dict:
    root = root.resolve()
    out, movie, info = _record(root, film_id)
    if _sha(movie.read_bytes()) != info["videoSHA256"]:
        raise ValueError("Immutable encoded film SHA mismatch")
    _probe(movie, info["fps"], info["outputSize"], info["frames"])
    for clip in info["clips"]:
        existing = verify_camera_flight(root, clip["flightId"])
        if existing["videoSHA256"] != clip["sourceMP4SHA256"]:
            raise ValueError("Source flight SHA mismatch")
        source = root / FLIGHTS / clip["flightId"] / "flight-manifest.json"
        if _sha(source.read_bytes()) != clip["sourceFlightManifestSHA256"]:
            raise ValueError("Source flight manifest SHA mismatch")
    for item in info["sampledFrames"]:
        image = out / item["file"]
        if image.is_symlink() or _sha(image.read_bytes()) != item["sha256"]:
            raise ValueError("Sampled frame changed")
    return {"status": "WINDOWS_TWO_WORLD_COVERED_CUT_VERIFIED",
            "videoSHA256": info["videoSHA256"],
            "relativePath": info["relativePath"], "frames": info["frames"],
            "fps": info["fps"], "durationSeconds": info["durationSeconds"],
            "sourceFlightsVerified": len(info["clips"]),
            "sourceVideosUnmodified": True,
            "transition": info["transition"], "sampledFramesVerified": len(info["sampledFrames"])}


def _media_root() -> Path:
    return Path(os.getenv("MEDIA_ROOT", "/app/generated"))


@router.post("/api/v1/media/multiplane-world-transition/render")
def render_worlds(payload: dict):
    try:
        return render_world_transition(_media_root(), payload)
    except FileExistsError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except (subprocess.SubprocessError, RuntimeError) as error:
        raise HTTPException(status_code=502, detail=str(error)) from error


@router.get("/api/v1/media/multiplane-world-transition/inspect/{film_id}/{which}")
def inspect_worlds(film_id: str, which: int):
    try:
        return inspect_world_transition(_media_root(), film_id, which)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@router.get("/api/v1/media/multiplane-world-transition/verify/{film_id}")
def verify_worlds(film_id: str):
    try:
        return verify_world_transition(_media_root(), film_id)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
