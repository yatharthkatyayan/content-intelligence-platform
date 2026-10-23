"""Immuntable local 25fps/grain visual finishing for a rights-aware review.

Preserves source video archive and source AAC actor audio. This is a style test,
not a DRM, copyright, or Content ID bypass and cannot assure rights clearance.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

SOURCE_NAME = "source89-jjk-s02e04-highlight-01-toji-geto-aml-corner-brand-r3-intermediate.mp4"
OUTPUT_NAME = "source89-jjk-s02e04-highlight-01-toji-geto-aml-corner-grain8-25fps-r1-review.mp4"
SHA_RE = re.compile(r"[0-9a-f]{64}\Z")
TARGET_FPS = 25
GRAIN_OPACITY = 0.08
MAX_INPUT_BYTES = 1024 * 1024 * 1024


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def probe(path: Path) -> dict:
    run = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        check=True, text=True, capture_output=True, timeout=50,
    )
    return json.loads(run.stdout)


def finish_graph() -> str:
    """8% visible grayscale grain composited over every edited picture frame."""
    # Both filter inputs use 25fps for deterministic timing. The existing
    # subtitles and AML corner mark are already baked into the source video.
    return (
        "[0:v:0]fps=25,format=yuv420p[base];"
        "[1:v:0]noise=alls=100:allf=t+u,format=yuv420p[grain];"
        "[base][grain]blend=all_expr='A*0.92+B*0.08':shortest=1,"
        "format=yuv420p[finished]"
    )


def make_preview(
    media_root: Path, *, source_file_name: str, source_sha256: str,
    output_file_name: str, output_fps: int, grain_opacity: float,
    audio_mode: str,
) -> dict:
    if (source_file_name != SOURCE_NAME or output_file_name != OUTPUT_NAME
            or output_fps != TARGET_FPS or isinstance(output_fps, bool)
            or type(grain_opacity) is not float or grain_opacity != GRAIN_OPACITY
            or audio_mode != "PRESERVE_ORIGINAL"):
        raise ValueError("Only bounded E04 H01 25fps grain/branding preview is allowed")
    if not isinstance(source_sha256, str) or not SHA_RE.fullmatch(source_sha256):
        raise ValueError("Expected pinned current intermediate video SHA256")
    root = Path(media_root)
    if root.is_symlink():
        raise ValueError("Unsafe media root")
    videos = root / "videos"
    if videos.is_symlink() or not videos.is_dir():
        raise FileNotFoundError("Missing regular generated/videos directory")
    source = videos / SOURCE_NAME
    output = videos / OUTPUT_NAME
    sidecar = videos / (OUTPUT_NAME[:-4] + ".finish-review.json")
    if (source.is_symlink() or not source.is_file()
            or not 1024 <= source.stat().st_size <= MAX_INPUT_BYTES):
        raise FileNotFoundError("Pinned new corner-brand intermediate is not on Windows")
    if sha256(source) != source_sha256:
        raise ValueError("The intermediate SHA changed; refuse to edit another video")
    if output.exists() or sidecar.exists():
        raise ValueError("Review output already exists and cannot be replaced")

    source_info = probe(source)
    streams = source_info.get("streams", [])
    visual = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    duration = float(source_info.get("format", {}).get("duration") or 0)
    if (len(visual) != 1 or len(audio) != 1
            or visual[0].get("codec_name") != "h264"
            or audio[0].get("codec_name") != "aac"
            or int(visual[0].get("width", 0)) != 1080
            or int(visual[0].get("height", 0)) != 1080
            or not 20 < duration < 180):
        raise ValueError("Expected existing 1080-square no-narration H264/AAC Highlight")

    fd, staged_name = tempfile.mkstemp(prefix=".cosmetic-finish-", suffix=".mp4", dir=videos)
    os.close(fd)
    staged = Path(staged_name)
    try:
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(source),
            "-f", "lavfi", "-i", "color=c=gray:s=1080x1080:r=25",
            "-filter_complex", finish_graph(),
            "-map", "[finished]", "-map", "0:a:0",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", "25",
            "-c:a", "copy",
            "-map_metadata", "-1", "-map_chapters", "-1",
            "-t", f"{duration:.3f}", "-movflags", "+faststart",
            str(staged),
        ]
        try:
            subprocess.run(cmd, check=True, text=True, capture_output=True, timeout=1500)
        except subprocess.CalledProcessError as ex:
            raise ValueError("Visual finish failed: " + (ex.stderr or "")[-1200:]) from ex
        result = probe(staged)
        out_streams = result.get("streams", [])
        images = [x for x in out_streams if x.get("codec_type") == "video"]
        sounds = [x for x in out_streams if x.get("codec_type") == "audio"]
        actual = float(result.get("format", {}).get("duration") or 0)
        if (len(images) != 1 or len(sounds) != 1
                or images[0].get("codec_name") != "h264"
                or sounds[0].get("codec_name") != "aac"
                or int(images[0].get("width", 0)) != 1080
                or int(images[0].get("height", 0)) != 1080
                or images[0].get("avg_frame_rate") != "25/1"
                or abs(actual - duration) > 0.2):
            raise ValueError("25fps visual-finish stream validation failed")
        result_sha = sha256(staged)
        audit = {
            "status": "WINDOWS_COSMETIC_VIDEO_REVIEW_RIGHTS_UNVERIFIED",
            "sourceRelativePath": "generated/videos/" + SOURCE_NAME,
            "sourceSha256": source_sha256,
            "outputRelativePath": "generated/videos/" + OUTPUT_NAME,
            "outputSha256": result_sha,
            "durationSeconds": round(actual, 3),
            "videoWidth": 1080, "videoHeight": 1080,
            "outputFrameRate": "25/1",
            "grainOpacity": GRAIN_OPACITY,
            "metadataPolicy": "DROP_NONESSENTIAL_CONTAINER_AND_CHAPTER_METADATA",
            "sourceAudioPreserved": True,
            "audioPitchChanged": False,
            "oldCornerOverlayPreserved": True,
            "sourcePreserved": True,
            "doesNotGuaranteeContentIdClearance": True,
            "youtubeUploaded": False,
        }
        os.link(staged, output)
        try:
            with sidecar.open("x", encoding="utf-8") as f:
                json.dump(audit, f, indent=2, sort_keys=True)
                f.write("\n")
        except Exception:
            output.unlink(missing_ok=True)
            raise
        if sha256(output) != result_sha or sha256(source) != source_sha256:
            raise ValueError("Independent output or original SHA readback failed")
        return audit
    finally:
        staged.unlink(missing_ok=True)
