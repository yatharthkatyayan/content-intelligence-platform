"""Single H05 low-level phonk review: preserve the approved video and native dub.

The only soundtrack source is a locally mounted user-supplied video in
generated/audio/phonk. No remote downloads, publishing, or original edits.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

MASTER = "source87-jjk-s02e02-highlight-05-amvv2-novo-smaller-transparent-logo-larger-captions-pilot-r2.mp4"
MASTER_SHA256 = "8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2"
OUTPUT = "source87-jjk-s02e02-highlight-05-amvv2-r2-roomlost-phonk-review-r2-louder.mp4"
SUFFIXES = {".mp4", ".mkv", ".mov", ".webm", ".m4v"}
FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._ ()-]{0,170}\.(?:mp4|mkv|mov|webm|m4v)\Z", re.I)
SHA256 = re.compile(r"[a-f0-9]{64}\Z")
MAX_SIZE = 800 * 1024 * 1024


def file_sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def probe(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True, timeout=45,
    )
    return json.loads(result.stdout)


def phonk_dir(root: Path) -> Path:
    base = Path(root)
    audio = base / "audio"
    phonk = audio / "phonk"
    for directory in (base, audio, phonk):
        if directory.is_symlink():
            raise ValueError("Refusing symlink in generated/audio/phonk")
    if not base.is_dir():
        raise FileNotFoundError("generated media root unavailable")
    if phonk.exists() and not phonk.is_dir():
        raise ValueError("phonk source location is not a directory")
    return phonk


def checked_video(root: Path, name: str) -> Path:
    if not isinstance(name, str) or not FILENAME.fullmatch(name) or name in (".", ".."):
        raise ValueError("A safe flat phonk video filename is required")
    path = phonk_dir(root) / name
    if not path.is_file() or path.is_symlink():
        raise FileNotFoundError("Phonk video not found under generated/audio/phonk")
    if not 1024 <= path.stat().st_size <= MAX_SIZE:
        raise ValueError("Phonk video exceeds bounded file-size limits")
    return path


def list_phonk_videos(root: Path) -> dict:
    directory = phonk_dir(root)
    if not directory.exists():
        return {"relativeDirectory": "generated/audio/phonk", "folderExists": False,
                "videoCount": 0, "files": []}
    paths = sorted((p for p in directory.iterdir()
                    if p.suffix.lower() in SUFFIXES and FILENAME.fullmatch(p.name)),
                   key=lambda p: p.name.casefold())
    if len(paths) > 20:
        raise ValueError("Too many phonk videos for bounded inspection")
    files = []
    for path in paths:
        if path.is_symlink() or not path.is_file() or not 1024 <= path.stat().st_size <= MAX_SIZE:
            files.append({"fileName": path.name, "status": "UNSAFE_OR_OVERSIZED"})
            continue
        try:
            info = probe(path)
            streams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
            duration = float(info.get("format", {}).get("duration") or
                             (streams[0].get("duration") if streams else 0) or 0)
            files.append({
                "fileName": path.name,
                "relativePath": "generated/audio/phonk/" + path.name,
                "status": "LOCAL_SOURCE_AUDIO_PRESENT_RIGHTS_UNVERIFIED" if streams else "NO_AUDIO_STREAM",
                "sha256": file_sha(path),
                "sizeBytes": path.stat().st_size,
                "durationSeconds": round(duration, 3),
                "audioCodec": streams[0].get("codec_name") if streams else None,
                "sampleRate": streams[0].get("sample_rate") if streams else None,
                "channels": streams[0].get("channels") if streams else None,
            })
        except (ValueError, OSError, subprocess.SubprocessError, KeyError, TypeError):
            files.append({"fileName": path.name, "status": "UNREADABLE"})
    return {"relativeDirectory": "generated/audio/phonk",
            "folderExists": True, "videoCount": len(files), "files": files}


def make_phonk_mix_filtergraph(duration: float) -> str:
    """Audible normalized phonk bed, mild actor/SFX ducking and peak safety."""
    # Owner listened to phonk review r1 and found it inaudible. Normalize the
    # isolated phonk source to -14 LUFS, then place it about 2-4 dB below the
    # unchanged native bus (roughly -14 LUFS). This is an audible soundtrack,
    # NOT the old 0.105 / 0.16 gain plus 7:1 near-continuous ducking. Use only
    # mild attenuation under actors and impacts, with modest action swell.
    # Original anime audio (dub, SFX and source score) stays at unity gain.
    # The image, captions, and watermark are copied as H264, not re-rendered.
    fade_out_start = max(0.0, duration - 2.1)
    envelope = ("0.76+0.12*max(0,min(1,(t-23)/6))"
                "*max(0,min(1,(46-t)/6))")
    return (
        "[0:a:0]aresample=48000,asetpts=PTS-STARTPTS[native];"
        "[1:a:0]aresample=48000,asetpts=PTS-STARTPTS,"
        "highpass=f=45,lowpass=f=12500,"
        "loudnorm=I=-14:TP=-2:LRA=8,"
        f"volume='{envelope}':eval=frame,"
        f"afade=t=in:st=0:d=1,afade=t=out:st={fade_out_start:.3f}:d=2.1[bed];"
        "[bed][native]sidechaincompress=threshold=0.25:ratio=1.35:"
        "attack=15:release=300:makeup=1[ducked];"
        "[native][ducked]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.78:level=0:attack=5:release=70[mix]"
    )

def render_preview(root: Path, *, audio_video_file_name: str,
                   audio_video_sha256: str, start_seconds: float = 0.0) -> dict:
    """Copy approved H05 video bitstream; re-encode only a newly balanced AAC track."""
    if not isinstance(audio_video_sha256, str) or not SHA256.fullmatch(audio_video_sha256):
        raise ValueError("An actual verified phonk source SHA256 is required")
    if isinstance(start_seconds, bool) or not isinstance(start_seconds, (int, float)):
        raise ValueError("startSeconds must be a finite numeric offset")
    start = float(start_seconds)
    if not 0 <= start <= 1200 or start != start:
        raise ValueError("startSeconds outside supported range")

    generated = Path(root)
    videos = generated / "videos"
    if videos.is_symlink() or not videos.is_dir():
        raise ValueError("Missing regular generated/videos directory")
    master = videos / MASTER
    if not master.is_file() or master.is_symlink() or file_sha(master) != MASTER_SHA256:
        raise ValueError("Owner-approved AMV V2 r2 master is missing or changed")
    phonk = checked_video(generated, audio_video_file_name)
    if file_sha(phonk) != audio_video_sha256:
        raise ValueError("Phonk video SHA256 differs from approved inventory")

    master_info, music_info = probe(master), probe(phonk)
    vv = [s for s in master_info.get("streams", []) if s.get("codec_type") == "video"]
    aa = [s for s in master_info.get("streams", []) if s.get("codec_type") == "audio"]
    mm = [s for s in music_info.get("streams", []) if s.get("codec_type") == "audio"]
    if (len(vv) != 1 or vv[0].get("codec_name") != "h264"
            or int(vv[0].get("width", 0)) != 1080 or int(vv[0].get("height", 0)) != 1080
            or len(aa) != 1 or len(mm) < 1):
        raise ValueError("Expected 1080-square H264 master with dub AAC and phonk video with audio")
    duration = float(master_info.get("format", {}).get("duration") or 0)
    music_duration = float(music_info.get("format", {}).get("duration") or 0)
    if not 64.45 <= duration <= 64.60 or music_duration <= start + 0.5:
        raise ValueError("Unexpected approved master or insufficient phonk source duration")

    destination = videos / OUTPUT
    sidecar = videos / OUTPUT.replace(".mp4", ".phonk-review.json")
    if destination.exists() or sidecar.exists():
        raise ValueError("Immutable phonk preview already exists; refusing overwrite")

    filtergraph = make_phonk_mix_filtergraph(duration)
    handle, filename = tempfile.mkstemp(prefix=".h05-phonk-", suffix=".mp4", dir=videos)
    os.close(handle)
    temp = Path(filename)
    try:
        command = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(master),
            "-stream_loop", "-1", "-ss", f"{start:.3f}", "-i", str(phonk),
            "-filter_complex", filtergraph, "-map", "0:v:0", "-map", "[mix]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{duration:.3f}", "-movflags", "+faststart", str(temp),
        ]
        try:
            subprocess.run(command, check=True, capture_output=True, text=True, timeout=200)
        except subprocess.CalledProcessError as exc:
            raise ValueError("FFmpeg H05 audio mix failed: " + (exc.stderr or "")[-750:]) from exc
        actual = probe(temp)
        vo = [s for s in actual.get("streams", []) if s.get("codec_type") == "video"]
        ao = [s for s in actual.get("streams", []) if s.get("codec_type") == "audio"]
        output_duration = float(actual.get("format", {}).get("duration") or 0)
        if (len(vo) != 1 or vo[0].get("codec_name") != "h264"
                or int(vo[0].get("width", 0)) != 1080
                or int(vo[0].get("height", 0)) != 1080
                or len(ao) != 1 or ao[0].get("codec_name") != "aac"
                or abs(output_duration - duration) > 0.14):
            raise ValueError("H05 preview verification failed")
        mixed_sha = file_sha(temp)
        result = {
            "status": "WINDOWS_H05_ROOMLOST_REVIEW_ONLY_RIGHTS_UNVERIFIED",
            "sourceRelativePath": "generated/videos/" + MASTER,
            "sourceSha256": MASTER_SHA256,
            "phonkSourceRelativePath": "generated/audio/phonk/" + audio_video_file_name,
            "phonkSourceSha256": audio_video_sha256,
            "phonkStartSeconds": start,
            "phonkDurationSeconds": round(music_duration, 3),
            "phonkLoopedIfNeeded": start + duration > music_duration,
            "videoCodecCopied": True,
            "originalDubAndSfxRetained": True,
            "generatedNarrationAdded": False,
            "musicEnvelopes": {"sourceLoudnessTargetLufs": -14.0,
                               "quietBaseLinear": 0.76, "fightPeakLinear": 0.88,
                               "sidechainThreshold": 0.25, "sidechainRatio": 1.35,
                               "ownerLoudnessRevision": "r2-more-audible-than-r1"},
            "videoDurationSeconds": round(output_duration, 3),
            "previewRelativePath": "generated/videos/" + OUTPUT,
            "previewSha256": mixed_sha,
            "youtubeUploaded": False,
            "sourceMasterPreserved": True,
        }
        os.link(temp, destination)
        try:
            with sidecar.open("x", encoding="utf-8") as output:
                json.dump(result, output, indent=2, sort_keys=True)
                output.write("\n")
        except Exception:
            destination.unlink(missing_ok=True)
            raise
        if (file_sha(master) != MASTER_SHA256 or file_sha(phonk) != audio_video_sha256
                or file_sha(destination) != mixed_sha):
            raise ValueError("Independent final SHA readback failed")
        return result
    finally:
        temp.unlink(missing_ok=True)
