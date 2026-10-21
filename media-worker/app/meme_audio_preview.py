"""Constrained local meme sound discovery and independent review-only muxing.

Reads solely from generated/audio/meme and approved hash-pinned generated/videos
masters. It never changes the owner-approved generated/memes/Batch One release,
never performs publication, and never assumes local audio has cleared rights.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

AUDIO_SUFFIXES = {".mp3", ".m4a", ".wav", ".aac", ".ogg", ".flac", ".opus"}
AUDIO_FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._ ()-]{0,160}\.(?:mp3|m4a|wav|aac|ogg|flac|opus)\Z", re.I)
VIDEO_FILENAME = re.compile(r"meme-jjk-s02e[0-9]{2}-[A-Za-z0-9-]+-square-sdr-bold-r[1-9]\.mp4\Z")
SHA256 = re.compile(r"[a-f0-9]{64}\Z")
MAX_AUDIO_BYTES = 150 * 1024 * 1024


def _sha256(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(4 * 1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def _probe(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams",
         "-of", "json", str(path)],
        capture_output=True, text=True, timeout=25, check=True,
    )
    return json.loads(result.stdout)


def _audio_root(generated_root: Path) -> Path:
    base = Path(generated_root)
    audio_dir = base / "audio"
    meme_dir = audio_dir / "meme"
    for directory in (base, audio_dir, meme_dir):
        if directory.is_symlink():
            raise ValueError("Refusing symlinked meme audio directory")
    if not base.is_dir():
        raise ValueError("Missing generated media root")
    if meme_dir.exists() and not meme_dir.is_dir():
        raise ValueError("Meme audio must be a directory")
    return meme_dir


def _checked_audio(generated_root: Path, file_name: str) -> Path:
    if (not isinstance(file_name, str) or not AUDIO_FILENAME.fullmatch(file_name)
            or file_name in (".", "..")):
        raise ValueError("Audio must be a safe flat file under generated/audio/meme")
    root = _audio_root(generated_root)
    path = root / file_name
    if not path.is_file() or path.is_symlink():
        raise FileNotFoundError(f"Missing regular meme audio file: {file_name}")
    if not 100 <= path.stat().st_size <= MAX_AUDIO_BYTES:
        raise ValueError("Meme audio file size outside safe bounds")
    return path


def list_meme_audio(generated_root: Path) -> dict:
    root = _audio_root(generated_root)
    if not root.exists():
        return {"relativeDirectory": "generated/audio/meme",
                "folderExists": False, "files": [], "audioFileCount": 0}
    candidates = sorted(
        (p for p in root.iterdir()
         if p.suffix.lower() in AUDIO_SUFFIXES and AUDIO_FILENAME.fullmatch(p.name)),
        key=lambda p: p.name.lower(),
    )
    if len(candidates) > 40:
        raise ValueError("Meme audio inventory exceeds the bounded 40-file inspection limit")
    files = []
    for path in candidates:
        if path.is_symlink() or not path.is_file():
            files.append({"fileName": path.name, "status": "UNSAFE_SYMLINK_OR_NONFILE"})
            continue
        if not 100 <= path.stat().st_size <= MAX_AUDIO_BYTES:
            files.append({"fileName": path.name, "status": "UNSUPPORTED_FILE_SIZE"})
            continue
        try:
            info = _probe(path)
            streams = [s for s in info.get("streams", [])
                       if s.get("codec_type") == "audio"]
            if not streams:
                files.append({"fileName": path.name, "status": "NO_AUDIO_STREAM"})
                continue
            audio = streams[0]
            duration = float(info.get("format", {}).get("duration")
                             or audio.get("duration") or 0)
            files.append({
                "fileName": path.name,
                "status": "LOCAL_AUDIO_INSPECTED_RIGHTS_UNVERIFIED",
                "relativePath": f"generated/audio/meme/{path.name}",
                "sha256": _sha256(path),
                "sizeBytes": path.stat().st_size,
                "durationSeconds": round(duration, 3),
                "codec": audio.get("codec_name"),
                "sampleRate": audio.get("sample_rate"),
                "channels": audio.get("channels"),
                "format": info.get("format", {}).get("format_name"),
            })
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            files.append({"fileName": path.name, "status": "UNREADABLE_OR_INVALID",
                          "errorType": type(error).__name__})
    return {
        "relativeDirectory": "generated/audio/meme",
        "folderExists": True,
        "audioFileCount": len(files),
        "files": files,
    }


def render_meme_sound_preview(
    generated_root: Path,
    *, source_file_name: str, source_sha256: str,
    audio_file_name: str, audio_sha256: str,
    output_file_name: str, start_seconds: float = 0.0,
    alignment_mode: str = "MANUAL_START",
) -> dict:
    """Mux short local sound as AAC onto H.264-copied MP4, preview only."""
    for label, value in (("sourceSha256", source_sha256), ("audioSha256", audio_sha256)):
        if not isinstance(value, str) or not SHA256.fullmatch(value):
            raise ValueError(f"{label} must be the verified SHA256")
    if not isinstance(source_file_name, str) or not VIDEO_FILENAME.fullmatch(source_file_name):
        raise ValueError("Only versioned JJK meme masters are eligible")
    if alignment_mode not in {"MANUAL_START", "END_ALIGNED"}:
        raise ValueError("Unsupported soundtrack alignment mode")
    revision = "r2" if alignment_mode == "END_ALIGNED" else "r1"
    expected_output = source_file_name[:-4] + f"-soundtest-{revision}.mp4"
    if output_file_name != expected_output:
        raise ValueError("Audio pilot filename must be derived from the source name and revision")
    if (not isinstance(start_seconds, (int, float)) or isinstance(start_seconds, bool)
            or not 0 <= float(start_seconds) <= 300):
        raise ValueError("Invalid soundtrack offset")
    root = Path(generated_root)
    video_root = root / "videos"
    if root.is_symlink() or video_root.is_symlink() or not video_root.is_dir():
        raise ValueError("Canonical regular generated/videos required")
    source = video_root / source_file_name
    if source.is_symlink() or not source.is_file():
        raise FileNotFoundError("Original selected meme master not found")
    audio = _checked_audio(root, audio_file_name)
    if _sha256(source) != source_sha256:
        raise ValueError("Original Batch One master SHA mismatch")
    if _sha256(audio) != audio_sha256:
        raise ValueError("Provided meme audio SHA mismatch")
    vin = _probe(source)
    vstreams = [s for s in vin.get("streams", []) if s.get("codec_type") == "video"]
    astreams = [s for s in vin.get("streams", []) if s.get("codec_type") == "audio"]
    if len(vstreams) != 1 or astreams or vstreams[0].get("codec_name") != "h264":
        raise ValueError("Batch One input must be silent single-H264-stream MP4")
    if int(vstreams[0].get("width", 0)) != 1080 or int(vstreams[0].get("height", 0)) != 1080:
        raise ValueError("Only owner-accepted 1080-square inputs supported")
    duration = float(vin.get("format", {}).get("duration") or 0)
    if not 5 <= duration <= 10:
        raise ValueError("Meme duration outside safe pilot bounds")
    aud = _probe(audio)
    if not any(s.get("codec_type") == "audio" for s in aud.get("streams", [])):
        raise ValueError("Selected file is not playable audio")
    audio_duration = float(aud.get("format", {}).get("duration") or 0)
    if audio_duration <= 0:
        raise ValueError("Audio must have a positive duration")
    if alignment_mode == "END_ALIGNED":
        if float(start_seconds) != 0.0:
            raise ValueError("End-aligned audio derives its in-point; startSeconds must be zero")
        if audio_duration + 0.001 < duration:
            raise ValueError("Sound is shorter than the video; cannot align natural endings")
        # Choose the audio suffix ending at the video's final frame. The song's
        # ~9-second trend beat will play ~0.55 seconds into this 7.13s meme.
        chosen_start_seconds = max(0.0, audio_duration - duration)
    else:
        chosen_start_seconds = float(start_seconds)
    if chosen_start_seconds >= audio_duration:
        raise ValueError("Audio offset exceeds sound duration")
    output = video_root / output_file_name
    sidecar = video_root / (output_file_name[:-4] + ".soundtest.json")
    if output.exists() or sidecar.exists():
        raise ValueError("Refusing to overwrite existing sound preview or provenance")
    fd, temp_name = tempfile.mkstemp(prefix=".meme-sound-", suffix=".mp4", dir=video_root)
    os.close(fd)
    temp = Path(temp_name)
    try:
        fade_start = max(0.0, duration - 0.22)
        audio_input = (
            ["-ss", f"{chosen_start_seconds:.3f}", "-i", str(audio)]
            if alignment_mode == "END_ALIGNED"
            else ["-stream_loop", "-1", "-ss", f"{chosen_start_seconds:.3f}",
                  "-i", str(audio)]
        )
        audio_filter = (
            "loudnorm=I=-18:TP=-3:LRA=9"
            if alignment_mode == "END_ALIGNED"
            else (f"loudnorm=I=-18:TP=-3:LRA=9,"
                  f"afade=t=out:st={fade_start:.3f}:d=0.22")
        )
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(source),
            *audio_input,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
            "-ar", "48000", "-ac", "2",
            "-af", audio_filter,
            "-t", f"{duration:.3f}", "-movflags", "+faststart",
            "-f", "mp4", str(temp),
        ]
        try:
            subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=True)
        except subprocess.CalledProcessError as error:
            # Only the randomly allocated private temp file is overwriteable.
            # Surface bounded FFmpeg diagnostics without changing original media.
            raise ValueError(
                "Meme sound test FFmpeg mux failed: "
                + (error.stderr or type(error).__name__)[-750:]
            ) from error
        meta = _probe(temp)
        vs = [s for s in meta.get("streams", []) if s.get("codec_type") == "video"]
        aus = [s for s in meta.get("streams", []) if s.get("codec_type") == "audio"]
        result_duration = float(meta.get("format", {}).get("duration") or 0)
        if (len(vs) != 1 or vs[0].get("codec_name") != "h264"
                or int(vs[0].get("width", 0)) != 1080 or int(vs[0].get("height", 0)) != 1080
                or len(aus) != 1 or aus[0].get("codec_name") != "aac"
                or abs(result_duration - duration) > 0.12):
            raise ValueError("Sound pilot output media verification failed")
        preview_sha = _sha256(temp)
        provenance = {
            "status": "LOCAL_REVIEW_ONLY_RIGHTS_UNVERIFIED",
            "sourceRelativePath": f"generated/videos/{source_file_name}",
            "sourceSha256": source_sha256,
            "audioRelativePath": f"generated/audio/meme/{audio_file_name}",
            "audioSha256": audio_sha256,
            "startSeconds": round(chosen_start_seconds, 6),
            "alignmentMode": alignment_mode,
            "audioSourceDurationSeconds": audio_duration,
            "audioEndSeconds": round(min(audio_duration, chosen_start_seconds + duration), 6),
            "audioEndedWithVideo": alignment_mode == "END_ALIGNED",
            "audioFadedAtEnd": alignment_mode != "END_ALIGNED",
            "audioLoudnessTargetLUFS": -18,
            "audioTruePeakTargetDBTP": -3,
            "previewRelativePath": f"generated/videos/{output_file_name}",
            "previewSha256": preview_sha,
            "videoCodecCopied": True,
            "videoDurationSeconds": duration,
            "previewDurationSeconds": result_duration,
            "youtubeUploaded": False,
            "batchOneOriginalPreserved": True,
        }
        # Exclusive link will not overwrite a concurrent or historical MP4.
        os.link(temp, output)
        try:
            with sidecar.open("x", encoding="utf-8") as stream:
                json.dump(provenance, stream, indent=2, sort_keys=True)
                stream.write("\n")
        except Exception:
            output.unlink(missing_ok=True)
            raise
        if _sha256(source) != source_sha256 or _sha256(audio) != audio_sha256 or _sha256(output) != preview_sha:
            raise ValueError("Final preview readback SHA mismatch")
        return provenance
    finally:
        temp.unlink(missing_ok=True)
