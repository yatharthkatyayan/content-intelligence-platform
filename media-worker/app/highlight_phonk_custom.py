"""Safe local phonk inventory + immutable AMV V2 audio-only soundtrack review.

No external downloads, arbitrary filesystem paths, overwrites, GPU, or upload.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile

ALLOWED_EXTENSIONS = {
    ".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".opus",
    ".mp4", ".mkv", ".mov", ".webm", ".m4v",
}
NAME_RE = re.compile(
    r"[A-Za-z0-9][A-Za-z0-9._ ()-]{0,189}\."
    r"(?:mp3|m4a|aac|wav|flac|ogg|opus|mp4|mkv|mov|webm|m4v)\Z", re.I
)
VIDEO_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._ ()-]{0,189}\.mp4\Z", re.I)
SHA_RE = re.compile(r"[0-9a-f]{64}\Z")
MAX_SIZE = 800 * 1024 * 1024


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def probe(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True, check=True, text=True, timeout=45,
    )
    return json.loads(result.stdout)


def safe_directory(root: Path, sub: tuple[str, ...]) -> Path:
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Unsafe or missing generated root")
    candidate = root
    for name in sub:
        candidate = candidate / name
        if candidate.is_symlink():
            raise ValueError("Symlink media directory not permitted")
        if not candidate.is_dir():
            raise FileNotFoundError("Required local directory missing: " + "/".join(sub))
    return candidate


def safe_asset(directory: Path, name: str, *, video_only: bool = False) -> Path:
    if (not isinstance(name, str)
            or not (VIDEO_RE if video_only else NAME_RE).fullmatch(name)
            or name.startswith(".") or ".." in name):
        raise ValueError("Only safe flat media file names are supported")
    candidate = directory / name
    if not candidate.is_file() or candidate.is_symlink():
        raise FileNotFoundError("Requested verified local media is not present")
    if not 1024 <= candidate.stat().st_size <= MAX_SIZE:
        raise ValueError("Media file outside bounded size range")
    return candidate


def list_phonk_assets(root: Path) -> dict:
    try:
        directory = safe_directory(root, ("audio", "phonk"))
    except FileNotFoundError:
        return {"relativeDirectory": "generated/audio/phonk", "folderExists": False,
                "videoCount": 0, "audioOnlyCount": 0, "files": []}
    paths = sorted(
        (p for p in directory.iterdir()
         if p.suffix.lower() in ALLOWED_EXTENSIONS and NAME_RE.fullmatch(p.name)),
        key=lambda p: p.name.casefold(),
    )
    if len(paths) > 40:
        raise ValueError("Too many phonk assets to inspect safely")
    entries = []
    for path in paths:
        if not path.is_file() or path.is_symlink() or not 1024 <= path.stat().st_size <= MAX_SIZE:
            entries.append({"fileName": path.name, "status": "UNSAFE_OR_OVERSIZED"})
            continue
        try:
            info = probe(path)
            audios = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
            is_video = any(s.get("codec_type") == "video" for s in info.get("streams", []))
            duration = float(info.get("format", {}).get("duration") or
                             (audios[0].get("duration") if audios else 0) or 0)
            if not math.isfinite(duration) or duration <= 0:
                raise ValueError("Invalid duration")
            entries.append({
                "fileName": path.name,
                "relativePath": "generated/audio/phonk/" + path.name,
                "status": "LOCAL_AUDIO_PRESENT_RIGHTS_UNVERIFIED" if audios else "NO_AUDIO_STREAM",
                "assetType": "VIDEO_WITH_AUDIO" if is_video and audios else
                             ("AUDIO_ONLY" if audios else "NO_AUDIO"),
                "sha256": sha256(path),
                "durationSeconds": round(duration, 3),
                "sizeBytes": path.stat().st_size,
                "audioCodec": audios[0].get("codec_name") if audios else None,
            })
        except (ValueError, OSError, subprocess.SubprocessError, TypeError, KeyError):
            entries.append({"fileName": path.name, "status": "UNREADABLE"})
    return {
        "relativeDirectory": "generated/audio/phonk", "folderExists": True,
        "videoCount": sum(x.get("assetType") == "VIDEO_WITH_AUDIO" for x in entries),
        "audioOnlyCount": sum(x.get("assetType") == "AUDIO_ONLY" for x in entries),
        "files": entries,
    }


def make_audio_filter(
    duration: float, fight_start: float, fight_end: float,
    mix_profile: str = "BALANCED_R1",
) -> str:
    """Keep the old balanced r1 exactly, with an explicit owner r2 loud profile."""
    if mix_profile not in ("BALANCED_R1", "DIALOGUE_75_PERCENT"):
        raise ValueError("Unknown phonk mixing profile")
    fade_start = max(0.0, duration - 2.0)
    rise = max(0.0, fight_start - 1.5)
    fall = min(duration - 1.0, fight_end + 1.0)
    if mix_profile == "DIALOGUE_75_PERCENT":
        # About -2.50 dB music relative to a nominally matched dialogue bus;
        # this is a linear-level target, NOT isolated speech loudness analysis.
        # Mild compression avoids r1's excessive masking/inaudible attenuation.
        envelope = (
            f"0.75+0.10*max(0,min(1,(t-{rise:.3f})/1.5))"
            f"*max(0,min(1,({fall:.3f}-t)/1.5))"
        )
        compressor = (
            "[bed][native]sidechaincompress=threshold=0.40:ratio=1.1:"
            "attack=12:release=260:makeup=1[ducked];"
        )
    else:
        # Historical r1 is immutable and remains the unchanged default.
        envelope = (
            f"0.50+0.20*max(0,min(1,(t-{rise:.3f})/1.5))"
            f"*max(0,min(1,({fall:.3f}-t)/1.5))"
            f"-0.14*max(0,min(1,(t-{fall:.3f})/1.5))"
        )
        compressor = (
            "[bed][native]sidechaincompress=threshold=0.17:ratio=1.8:"
            "attack=12:release=260:makeup=1[ducked];"
        )
    return (
        "[0:a:0]aresample=48000,asetpts=PTS-STARTPTS[native];"
        "[1:a:0]aresample=48000,asetpts=PTS-STARTPTS,"
        "highpass=f=45,lowpass=f=12500,loudnorm=I=-14:TP=-2:LRA=8,"
        f"volume='{envelope}':eval=frame,"
        f"afade=t=in:st=0:d=0.65,afade=t=out:st={fade_start:.3f}:d=2[bed];"
        + compressor
        + "[native][ducked]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.82:level=0:attack=5:release=70[mix]"
    )


def render_phonk_overlay(
    root: Path, *, source_file_name: str, source_sha256: str,
    phonk_file_name: str, phonk_sha256: str, output_file_name: str,
    start_seconds: float, fight_start_seconds: float, fight_end_seconds: float,
    mix_profile: str = "BALANCED_R1",
) -> dict:
    if not all(isinstance(h, str) and SHA_RE.fullmatch(h)
               for h in (source_sha256, phonk_sha256)):
        raise ValueError("Exact verified source and music SHA256 are required")
    profiles = {"BALANCED_R1": "-phonk-r1-review.mp4",
                "DIALOGUE_75_PERCENT": "-phonk-r2-review.mp4"}
    if mix_profile not in profiles:
        raise ValueError("Unsupported phonk mixing profile")
    if (not isinstance(output_file_name, str)
            or not VIDEO_RE.fullmatch(output_file_name)
            or not output_file_name.endswith(profiles[mix_profile])
            or ".." in output_file_name):
        raise ValueError("Output must be a uniquely named immutable preview for the requested mix profile")
    if any(isinstance(x, bool) or not isinstance(x, (int, float))
           or not math.isfinite(float(x))
           for x in (start_seconds, fight_start_seconds, fight_end_seconds)):
        raise ValueError("Music and fight timing must be finite numbers")
    start = float(start_seconds)
    if start < 0 or start > 300:
        raise ValueError("Invalid source music start")

    root = Path(root)
    videos = safe_directory(root, ("videos",))
    library = safe_directory(root, ("audio", "phonk"))
    source = safe_asset(videos, source_file_name, video_only=True)
    song = safe_asset(library, phonk_file_name)
    if sha256(source) != source_sha256 or sha256(song) != phonk_sha256:
        raise ValueError("Source video or soundtrack SHA mismatch")
    video_info, song_info = probe(source), probe(song)
    video_streams = [x for x in video_info.get("streams", []) if x.get("codec_type") == "video"]
    native_streams = [x for x in video_info.get("streams", []) if x.get("codec_type") == "audio"]
    song_streams = [x for x in song_info.get("streams", []) if x.get("codec_type") == "audio"]
    if (len(video_streams) != 1 or video_streams[0].get("codec_name") != "h264"
            or int(video_streams[0].get("width", 0)) != 1080
            or int(video_streams[0].get("height", 0)) != 1080
            or len(native_streams) != 1 or not song_streams):
        raise ValueError("Expected square H264 highlight with native actor audio and soundtrack audio")
    duration = float(video_info.get("format", {}).get("duration") or 0)
    music_duration = float(song_info.get("format", {}).get("duration") or 0)
    if (not 12 <= duration <= 180 or not math.isfinite(music_duration)
            or start + duration > music_duration + 0.15):
        raise ValueError("Track must cover the complete Short without looping")
    if not 2 < fight_start_seconds < fight_end_seconds < duration - 3:
        raise ValueError("Fight impact window must be within the source Short")

    destination = videos / output_file_name
    sidecar = videos / output_file_name.replace(".mp4", ".phonk-review.json")
    if destination.exists() or sidecar.exists():
        raise ValueError("Refusing to replace an existing preview or sidecar")
    handle, name = tempfile.mkstemp(prefix=".phonk-preview-", suffix=".mp4", dir=videos)
    os.close(handle)
    temp = Path(name)
    try:
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(source), "-ss", f"{start:.3f}", "-i", str(song),
            "-filter_complex", make_audio_filter(duration, fight_start_seconds, fight_end_seconds, mix_profile),
            "-map", "0:v:0", "-map", "[mix]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{duration:.3f}", "-movflags", "+faststart", str(temp),
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=200)
        except subprocess.CalledProcessError as err:
            raise ValueError("FFmpeg soundtrack preview failed: " + (err.stderr or "")[-700:]) from err
        result_probe = probe(temp)
        video = [x for x in result_probe.get("streams", []) if x.get("codec_type") == "video"]
        audio = [x for x in result_probe.get("streams", []) if x.get("codec_type") == "audio"]
        actual = float(result_probe.get("format", {}).get("duration") or 0)
        if (len(video) != 1 or video[0].get("codec_name") != "h264"
                or len(audio) != 1 or audio[0].get("codec_name") != "aac"
                or int(video[0].get("width", 0)) != 1080
                or int(video[0].get("height", 0)) != 1080
                or abs(actual - duration) > 0.14):
            raise ValueError("Mixed output integrity check failed")
        output_sha = sha256(temp)
        result = {
            "status": "WINDOWS_AMV_PHONK_REVIEW_ONLY_RIGHTS_UNVERIFIED",
            "sourceRelativePath": "generated/videos/" + source_file_name,
            "sourceSha256": source_sha256, "sourceMasterPreserved": True,
            "phonkSourceRelativePath": "generated/audio/phonk/" + phonk_file_name,
            "phonkSourceSha256": phonk_sha256,
            "phonkStartSeconds": round(start, 3),
            "musicLooped": False,
            "videoCodecCopied": True,
            "originalDubAndSfxRetained": True,
            "musicMix": {
                "profile": mix_profile,
                "musicSourceLufs": -14,
                "baseLinear": 0.75 if mix_profile == "DIALOGUE_75_PERCENT" else 0.50,
                "fightPeakLinear": 0.85 if mix_profile == "DIALOGUE_75_PERCENT" else 0.70,
                "postImpactLinear": 0.75 if mix_profile == "DIALOGUE_75_PERCENT" else 0.36,
                "sidechainRatio": 1.1 if mix_profile == "DIALOGUE_75_PERCENT" else 1.8,
                "impactStartSeconds": fight_start_seconds,
                "impactEndSeconds": fight_end_seconds,
            },
            "durationSeconds": round(actual, 3),
            "previewRelativePath": "generated/videos/" + output_file_name,
            "previewSha256": output_sha, "youtubeUploaded": False,
        }
        os.link(temp, destination)  # atomic create, not overwrite
        try:
            with sidecar.open("x", encoding="utf-8") as handle:
                json.dump(result, handle, indent=2, sort_keys=True)
                handle.write("\n")
        except Exception:
            destination.unlink(missing_ok=True)
            raise
        if (sha256(source) != source_sha256 or sha256(song) != phonk_sha256
                or sha256(destination) != output_sha):
            raise ValueError("Independent final SHA verification failed")
        return result
    finally:
        temp.unlink(missing_ok=True)
