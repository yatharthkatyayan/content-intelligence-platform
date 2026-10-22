"""Owner-scoped music-only-pause cleanup of ORIGINAL H05 AMV V2 r2.

This is not a source separator: in carefully reviewed speech/action-free
pauses the mixed native soundtrack is smoothly faded to silence. Do not touch
moving-action sequences or the independently rendered ROOMLOST previews.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

SOURCE_NAME = (
    "source87-jjk-s02e02-highlight-05-amvv2-novo-smaller-transparent-logo-"
    "larger-captions-pilot-r2.mp4"
)
SOURCE_SHA256 = "8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2"
OUTPUT_NAME = (
    "source87-jjk-s02e02-highlight-05-amvv2-r2-"
    "native-score-quiet-gaps-muted-review-r1.mp4"
)

# Based on the immutable 7-scene, 83-word H05 r2 original render plan.
# Output word margins: tortoise end 20.38 -> Read start 21.72;
# Kuroi end 56.67 -> Oh start 59.05;
# has... end 61.31 -> Kuroi start 62.55.
# No muting 25.65-43.09: Gojo Blue + fighting impacts; no muting
# 45.08-47.73: special-effect/power-up noise. Silence a bounded subset ONLY.
PAUSES: tuple[tuple[float, float], ...] = (
    (20.70, 21.44),
    (57.00, 58.72),
    (61.64, 62.28),
)
RAMP_SECONDS = 0.16
RENDER_PLAN_REPO_PATH = (
    "docs/short-production-runs/"
    "2026-10-23-source87-e02-h05-amvv2-neon-glitch-no-vo-"
    "smaller-transparent-logo-larger-caption-PILOT-R2.json"
)


def sha256(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(4 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def inspect(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True, timeout=45,
    )
    return json.loads(result.stdout)


def native_gain_at(seconds: float) -> float:
    """Deterministic reference for FFmpeg's narrow cosine-free fade envelopes."""
    gain = 1.0
    for start, end in PAUSES:
        fade_in_silence = max(0.0, min(1.0, (seconds - start) / RAMP_SECONDS))
        fade_out_silence = max(0.0, min(1.0, (end - seconds) / RAMP_SECONDS))
        gain *= 1.0 - fade_in_silence * fade_out_silence
    return gain


def filtergraph() -> str:
    expressions = []
    for start, end in PAUSES:
        expressions.append(
            "(1-min(max((t-%.2f)/%.2f,0),1)*"
            "min(max((%.2f-t)/%.2f,0),1))"
            % (start, RAMP_SECONDS, end, RAMP_SECONDS)
        )
    return (
        "[0:a:0]aresample=48000,asetpts=PTS-STARTPTS,"
        "volume='" + "*".join(expressions) + "':eval=frame[clean]"
    )


def run_original_h05_r2_cleanup(root: Path) -> dict:
    """Write a NEW audio-only review; never overwrite or modify H05 r2."""
    root = Path(root)
    video_dir = root / "videos"
    if video_dir.is_symlink() or not video_dir.is_dir():
        raise ValueError("Expected normal generated/videos directory")
    master = video_dir / SOURCE_NAME
    destination = video_dir / OUTPUT_NAME
    sidecar = destination.with_suffix(".quiet-gap-cleanup.json")
    if not master.is_file() or master.is_symlink():
        raise FileNotFoundError("Approved H05 r2 original is unavailable")
    if sha256(master) != SOURCE_SHA256:
        raise ValueError("Original H05 r2 SHA changed; refusing to modify")
    if destination.exists() or sidecar.exists():
        raise ValueError("Immutable H05 quiet-gap review already exists")

    source = inspect(master)
    video = [x for x in source.get("streams", [])
             if x.get("codec_type") == "video"]
    audio = [x for x in source.get("streams", [])
             if x.get("codec_type") == "audio"]
    duration = float(source.get("format", {}).get("duration") or 0)
    if not (
        64.45 <= duration <= 64.60
        and len(video) == 1 and video[0].get("codec_name") == "h264"
        and int(video[0].get("width", 0)) == 1080
        and int(video[0].get("height", 0)) == 1080
        and len(audio) == 1 and audio[0].get("codec_name") == "aac"
    ):
        raise ValueError("Unexpected H05 r2 video/audio or duration")
    if any(a < 0 or b <= a + 2 * RAMP_SECONDS or b > duration
           for a, b in PAUSES):
        raise ValueError("Unsafe or overlapping source mute intervals")
    if any(PAUSES[n][1] >= PAUSES[n + 1][0]
           for n in range(len(PAUSES) - 1)):
        raise ValueError("Mute windows must not overlap")

    fd, name = tempfile.mkstemp(
        prefix=".h05-original-r2-native-score-", suffix=".mp4", dir=video_dir
    )
    os.close(fd)
    temp = Path(name)
    try:
        command = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(master), "-filter_complex", filtergraph(),
            "-map", "0:v:0", "-map", "[clean]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-ac", "2", "-t", f"{duration:.3f}",
            "-movflags", "+faststart", str(temp),
        ]
        try:
            subprocess.run(
                command, check=True, capture_output=True, text=True, timeout=180
            )
        except subprocess.CalledProcessError as error:
            raise ValueError(
                "H05 native score cleanup FFmpeg failure: " +
                (error.stderr or "")[-650:]
            ) from error

        result_info = inspect(temp)
        new_video = [x for x in result_info.get("streams", [])
                     if x.get("codec_type") == "video"]
        new_audio = [x for x in result_info.get("streams", [])
                     if x.get("codec_type") == "audio"]
        result_duration = float(result_info.get("format", {}).get("duration") or 0)
        if not (
            len(new_video) == 1 and len(new_audio) == 1
            and new_video[0].get("codec_name") == "h264"
            and int(new_video[0].get("width", 0)) == 1080
            and int(new_video[0].get("height", 0)) == 1080
            and new_audio[0].get("codec_name") == "aac"
            and abs(result_duration - duration) < 0.14
        ):
            raise ValueError("H05 native-score cleanup output probe mismatch")

        result_hash = sha256(temp)
        details = {
            "status": "H05_ORIGINAL_R2_NATIVE_SCORE_QUIET_PAUSES_REVIEW_ONLY",
            "sourcePath": "generated/videos/" + SOURCE_NAME,
            "sourceSha256": SOURCE_SHA256,
            "sourcePlan": RENDER_PLAN_REPO_PATH,
            "outputPath": "generated/videos/" + OUTPUT_NAME,
            "outputSha256": result_hash,
            "durationSeconds": round(result_duration, 3),
            "width": 1080,
            "height": 1080,
            "videoStreamCopied": True,
            "preserveOriginalDubAndCombatAudio": True,
            "musicStemSeparated": False,
            "mutingMethod": "TINY_VERIFIED_DIALOGUE_AND_ACTION_FREE_NATIVE_GAPS_ONLY",
            "muteGapsSeconds": [
                {"start": start, "end": end, "rampSeconds": RAMP_SECONDS}
                for start, end in PAUSES
            ],
            "longBlueFightSegmentPreserved": True,
            "originalNativeScoreNotGloballyRemoved": True,
            "externalMusicAdded": False,
            "roomlostPreviewR1R2Untouched": True,
            "sourceMasterPreserved": True,
            "youtubeUploaded": False,
        }
        os.link(temp, destination)
        try:
            with sidecar.open("x", encoding="utf-8") as output:
                json.dump(details, output, indent=2, sort_keys=True)
                output.write("\n")
        except Exception:
            destination.unlink(missing_ok=True)
            raise
        if sha256(destination) != result_hash or sha256(master) != SOURCE_SHA256:
            raise ValueError("Independent final SHA verification failed")
        return details
    finally:
        temp.unlink(missing_ok=True)
