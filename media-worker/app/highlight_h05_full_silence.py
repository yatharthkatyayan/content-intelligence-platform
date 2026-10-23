"""Video-only, absolutely silent derivative of approved ORIGINAL H05 AMV V2 r2.

User explicitly wants ALL native audio removed, including English dialogue.
An MP4 with no audio stream is stronger than zero-volume AAC: not a single
voice, music note, fight impact, ambience, or external track can play.
Never modify source, prior dialogue-only reviews, or ROOMLOST mixes.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile

from .highlight_h05_native_score_cleanup import (
    SOURCE_NAME, SOURCE_SHA256, inspect, sha256,
)

OUTPUT_NAME = (
    "source87-jjk-s02e02-highlight-05-amvv2-r2-"
    "fully-silent-video-only-review-r1.mp4"
)


def render_original_h05_r2_video_only(root: Path) -> dict:
    videos = Path(root) / "videos"
    if not videos.is_dir() or videos.is_symlink():
        raise ValueError("Expected regular generated/videos directory")
    source = videos / SOURCE_NAME
    destination = videos / OUTPUT_NAME
    sidecar = videos / OUTPUT_NAME.replace(".mp4", ".silent-review.json")
    if not source.is_file() or source.is_symlink():
        raise FileNotFoundError("Approved original H05 r2 master unavailable")
    if sha256(source) != SOURCE_SHA256:
        raise ValueError("Approved H05 r2 source SHA256 mismatch")
    if destination.exists() or sidecar.exists():
        raise ValueError("Immutable H05 r2 fully-silent review already exists")

    original = inspect(source)
    original_video = [
        v for v in original.get("streams", [])
        if v.get("codec_type") == "video"
    ]
    original_audio = [
        a for a in original.get("streams", [])
        if a.get("codec_type") == "audio"
    ]
    duration = float(original.get("format", {}).get("duration") or 0)
    if (not 64.45 <= duration <= 64.60
            or len(original_video) != 1
            or len(original_audio) != 1
            or original_video[0].get("codec_name") != "h264"
            or original_audio[0].get("codec_name") != "aac"
            or int(original_video[0].get("width") or 0) != 1080
            or int(original_video[0].get("height") or 0) != 1080):
        raise ValueError("Unexpected owner-approved original H05 r2 specification")

    handle, temp_name = tempfile.mkstemp(
        prefix=".h05-r2-video-only-", suffix=".mp4", dir=videos
    )
    os.close(handle)
    temp = Path(temp_name)
    try:
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(source),
            "-map", "0:v:0", "-c:v", "copy",
            "-an", "-sn", "-dn",
            "-movflags", "+faststart", str(temp),
        ]
        try:
            subprocess.run(
                cmd, check=True, capture_output=True, text=True, timeout=140
            )
        except subprocess.CalledProcessError as exc:
            raise ValueError(
                "FFmpeg fully silent H05 r2 remux failed: "
                + (exc.stderr or "")[-750:]
            ) from exc

        outcome = inspect(temp)
        video = [
            v for v in outcome.get("streams", [])
            if v.get("codec_type") == "video"
        ]
        not_video = [
            x for x in outcome.get("streams", [])
            if x.get("codec_type") != "video"
        ]
        result_duration = float(outcome.get("format", {}).get("duration") or 0)
        if (len(video) != 1 or not_video
                or video[0].get("codec_name") != "h264"
                or int(video[0].get("width") or 0) != 1080
                or int(video[0].get("height") or 0) != 1080
                or abs(result_duration - duration) > 0.15):
            raise ValueError("Output not verified as matching VIDEO-ONLY H05 r2")
        digest = sha256(temp)
        report = {
            "status": "WINDOWS_H05_ORIGINAL_AMV_V2_R2_FULLY_SILENT_REVIEW",
            "originalRelativePath": "generated/videos/" + SOURCE_NAME,
            "originalSha256": SOURCE_SHA256,
            "outputRelativePath": "generated/videos/" + OUTPUT_NAME,
            "outputSha256": digest,
            "durationSeconds": round(result_duration, 3),
            "width": 1080,
            "height": 1080,
            "videoCodecStreamCopied": True,
            "numberOfVideoStreams": len(video),
            "numberOfAudioStreams": 0,
            "hasAudioStream": False,
            "dialogueRemoved": True,
            "backgroundMusicRemoved": True,
            "soundEffectsRemoved": True,
            "narrationPresent": False,
            "priorRoomlostAndDialogueReviewsPreserved": True,
            "originalMasterPreserved": True,
            "youtubeUploaded": False,
        }
        os.link(temp, destination)
        try:
            with sidecar.open("x", encoding="utf-8") as fp:
                json.dump(report, fp, indent=2, sort_keys=True)
                fp.write("\n")
        except Exception:
            destination.unlink(missing_ok=True)
            raise
        if sha256(destination) != digest or sha256(source) != SOURCE_SHA256:
            raise ValueError("Final full SHA readback failed")
        return report
    finally:
        temp.unlink(missing_ok=True)
