"""Constrained read-only inspection of existing user-supplied Fishing viral-hook files.

Only folders named hooks / viral-hooks inside host-mounted generated or local-media.
No downloads, network, generic user path, shell, writes, or public media upload.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import subprocess
from pathlib import Path

ALLOWED_FOLDERS = {"hooks", "viral hooks", "viral-hooks"}
EXTS = {".mp4", ".mkv", ".mov", ".webm", ".m4v"}
MAX_FILE_BYTES = 8 * 1024 * 1024 * 1024


def _folders(generated_root: Path, local_media_root: Path) -> list[tuple[str, Path, Path]]:
    results = []
    for source, root in (("generated", Path(generated_root)), ("local-media", Path(local_media_root))):
        if not root.is_dir() or root.is_symlink():
            continue
        real_root = root.resolve()
        # Strictly one known folder name at the root, or nested 1 level beneath
        # generated; never enumerate arbitrary host directories.
        candidates = [p for p in root.iterdir() if p.is_dir() and not p.is_symlink()]
        if source == "generated":
            for parent in list(candidates):
                if parent.name.lower() in ("assets", "media", "video", "videos"):
                    candidates.extend(
                        p for p in parent.iterdir() if p.is_dir() and not p.is_symlink()
                    )
        for folder in candidates:
            if folder.name.casefold() not in ALLOWED_FOLDERS:
                continue
            resolved = folder.resolve()
            if not resolved.is_relative_to(real_root):
                continue
            results.append((source, folder, root))
    return results


def _candidate_files(generated_root: Path, local_media_root: Path):
    matches = []
    for source, folder, root in _folders(generated_root, local_media_root):
        for file in sorted(folder.rglob("*")):
            if not file.is_file() or file.is_symlink() or file.suffix.lower() not in EXTS:
                continue
            if len(file.relative_to(folder).parts) > 3:
                continue
            if not file.resolve().is_relative_to(folder.resolve()):
                continue
            if file.stat().st_size > MAX_FILE_BYTES:
                continue
            relative = file.relative_to(root).as_posix()
            identifier = hashlib.sha256((source + ":" + relative).encode("utf8")).hexdigest()[:20]
            matches.append((identifier, source, relative, file))
    return matches


def _probe(path: Path) -> dict:
    cp = subprocess.run(
        ["ffprobe", "-hide_banner", "-v", "error", "-show_streams",
         "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True, timeout=45,
    )
    obj = json.loads(cp.stdout)
    stream = next((x for x in obj.get("streams", []) if x.get("codec_type") == "video"), {})
    audio = next((x for x in obj.get("streams", []) if x.get("codec_type") == "audio"), {})
    dur = float(obj.get("format", {}).get("duration", 0))
    return {
        "durationSeconds": round(dur, 3), "width": stream.get("width"),
        "height": stream.get("height"), "videoCodec": stream.get("codec_name"),
        "frameRate": stream.get("avg_frame_rate"),
        "audioPresent": bool(audio), "audioCodec": audio.get("codec_name"),
    }


def inventory(generated_root: Path, local_media_root: Path) -> dict:
    folders = [
        {"rootType": source, "folder": folder.relative_to(root).as_posix()}
        for source, folder, root in _folders(generated_root, local_media_root)
    ]
    entries = []
    for identifier, source, relative, file in _candidate_files(generated_root, local_media_root)[:50]:
        try:
            metadata = _probe(file)
        except (ValueError, subprocess.CalledProcessError, json.JSONDecodeError):
            metadata = {"status": "INVALID_VIDEO_OR_PROBE_FAILED"}
        entries.append({
            "hookId": identifier, "rootType": source,
            "relativePath": relative, "fileName": file.name,
            "sizeBytes": file.stat().st_size, **metadata,
        })
    return {"status": "READ_ONLY_HOST_HOOK_INVENTORY", "folders": folders,
            "hookCount": len(entries), "hooks": entries,
            "searchedRoots": ["generated", "local-media"]}


def preview(generated_root: Path, local_media_root: Path, request: dict) -> dict:
    if not isinstance(request, dict) or set(request) - {"hookId", "timestampsSeconds"}:
        raise ValueError("Hook preview only supports hookId and timestampsSeconds")
    hook_id = request.get("hookId")
    if not isinstance(hook_id, str) or len(hook_id) != 20:
        raise ValueError("Select an exact inventoried hookId")
    found = [x for x in _candidate_files(generated_root, local_media_root) if x[0] == hook_id]
    if len(found) != 1:
        raise FileNotFoundError("Hook ID is absent or ambiguous")
    ident, source, relative, path = found[0]
    meta = _probe(path)
    timestamps = request.get("timestampsSeconds")
    if not isinstance(timestamps, list) or not 1 <= len(timestamps) <= 6:
        raise ValueError("Provide 1–6 hook frame timestamps")
    frames = []
    for value in timestamps:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Hook frame time must be a number")
        t = float(value)
        if not math.isfinite(t) or t < 0 or t >= meta["durationSeconds"]:
            raise ValueError("Hook frame time outside video")
        result = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
             "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
             "-vf", "scale='min(400,iw)':-2", "-q:v", "7",
             "-f", "image2", "-vcodec", "mjpeg", "pipe:1"],
            capture_output=True, check=True, timeout=45,
        )
        frames.append({"timestampSeconds": round(t, 3), "mimeType": "image/jpeg",
                       "base64Data": base64.b64encode(result.stdout).decode("ascii")})
    return {"hookId": ident, "relativePath": relative, **meta, "samples": frames,
            "readOnly": True}
