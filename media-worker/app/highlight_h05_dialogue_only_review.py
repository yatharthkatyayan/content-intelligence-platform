"""H05 ORIGINAL AMV V2 r2 - strict native dialogue-only audio review.

Owner explicitly wants NO mixed native sound whenever there is no dubbed
dialogue. Source stereo AAC contains score+voices+impacts in one track; this
deliberately mutes ALL of it during unvoiced intervals (including impacts).
NO ROOMLOST phonk. This is an isolated, opt-in, non-destructive review.

Word boundaries were projected from the 83 verified dialogue words in the
7-scene original r2 CreativePlan (source epoch -> concatenated output clock).
Small pre/post-roll protects boundary syllables and ~213 ms mux drift.
The transcript may omit uncaptioned vocalizations: human audio review still
required to approve the aggressive silence behavior.
"""
from __future__ import annotations

from array import array
import json
import os
from pathlib import Path
import subprocess
import tempfile

from .highlight_h05_native_score_cleanup import (
    SOURCE_NAME, SOURCE_SHA256, RENDER_PLAN_REPO_PATH, inspect, sha256,
)

OUTPUT_NAME = (
    "source87-jjk-s02e02-highlight-05-amvv2-r2-dialogue-only-audio-review-r1.mp4"
)
RAMP_SECONDS = 0.10
SOURCE_WORD_COUNT = 83
PROTECTION_PRE_ROLL_SECONDS = 0.24
PROTECTION_POST_ROLL_SECONDS = 0.44
SOURCE_NOMINAL_SCENES_SECONDS = 64.310
EXPECTED_MP4_DURATION_SECONDS = 64.523
# Pinned, derived protected islands after word pre-/post-roll and safe merging.
SPEECH_WINDOWS = (
    (0.000, 3.380),
    (3.603, 7.839),
    (8.060, 9.740),
    (9.928, 13.470),
    (13.931, 16.166),
    (16.436, 20.819),
    (21.480, 24.047),
    (24.626, 26.086),
    (42.980, 45.524),
    (47.490, 53.335),
    (53.917, 57.110),
    (58.810, 61.750),
    (62.310, 64.150),
)


def gain_at(seconds: float) -> float:
    """Python test oracle matching FFmpeg speech island envelope."""
    if not 0 <= seconds <= EXPECTED_MP4_DURATION_SECONDS:
        return 0.0
    level = 0.0
    for start, end in SPEECH_WINDOWS:
        up = (1.0 if start == 0.0 else
              max(0.0, min(1.0, (seconds - start) / RAMP_SECONDS)))
        down = max(0.0, min(1.0, (end - seconds) / RAMP_SECONDS))
        level += up * down
    return min(1.0, level)


def dialogue_only_filtergraph() -> str:
    """One audio input only, not a separation model or second soundtrack."""
    islands = []
    for start, end in SPEECH_WINDOWS:
        exit_fade = "min(max((%.3f-t)/%.2f,0),1)" % (end, RAMP_SECONDS)
        if start == 0.0:
            islands.append("(" + exit_fade + ")")
        else:
            entrance = "min(max((t-%.3f)/%.2f,0),1)" % (start, RAMP_SECONDS)
            islands.append("(" + entrance + "*" + exit_fade + ")")
    expression = "min(1," + "+".join(islands) + ")"
    return ("[0:a:0]aresample=48000,asetpts=PTS-STARTPTS,"
            "volume='" + expression + "':eval=frame[voice]")


def sample_pcm_peak(path: Path, start: float, span: float = 0.7) -> int:
    """Physically decode the NEW AAC to check action-only region is silent."""
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
         "-ss", f"{start:.3f}", "-t", f"{span:.3f}", "-i", str(path),
         "-map", "0:a:0", "-ac", "1", "-ar", "16000",
         "-f", "s16le", "-acodec", "pcm_s16le", "-"],
        check=True, capture_output=True, timeout=35,
    )
    samples = array("h")
    samples.frombytes(result.stdout)
    if not samples:
        raise ValueError("Cannot decode expected H05 audio-audit window")
    return max(abs(x) for x in samples)


def render_original_r2_dialogue_only(root: Path) -> dict:
    videos = Path(root) / "videos"
    master = videos / SOURCE_NAME
    dest = videos / OUTPUT_NAME
    sidecar = dest.with_suffix(".dialogue-only-review.json")
    if videos.is_symlink() or not videos.is_dir() or master.is_symlink():
        raise ValueError("Expected regular generated/videos + original H05 r2")
    if not master.is_file() or sha256(master) != SOURCE_SHA256:
        raise ValueError("Owner-approved original r2 SHA mismatch/unavailable")
    if dest.exists() or sidecar.exists():
        raise ValueError("Immutable H05 r2 dialogue-only review already exists")
    info = inspect(master)
    video = [x for x in info.get("streams", []) if x.get("codec_type") == "video"]
    audio = [x for x in info.get("streams", []) if x.get("codec_type") == "audio"]
    length = float(info.get("format", {}).get("duration") or 0)
    if (not 64.45 < length < 64.60 or len(video) != 1 or len(audio) != 1
            or video[0].get("codec_name") != "h264"
            or audio[0].get("codec_name") != "aac"
            or int(video[0].get("width", 0)) != 1080
            or int(video[0].get("height", 0)) != 1080):
        raise ValueError("Unexpected H05 r2 video/audio specification")
    if not all(0 <= a < z <= length for a, z in SPEECH_WINDOWS):
        raise ValueError("Invalid speech windows")
    if any(SPEECH_WINDOWS[i][1] >= SPEECH_WINDOWS[i + 1][0]
           for i in range(len(SPEECH_WINDOWS) - 1)):
        raise ValueError("Speech windows overlap")
    if gain_at(30.2) != 0 or gain_at(38.5) != 0:
        raise ValueError("Action-only passages must now be SILENT by owner request")
    if gain_at(1.1) < 0.99 or gain_at(59.5) < 0.99:
        raise ValueError("Protecting dialogue is mandatory")

    handle, name = tempfile.mkstemp(
        prefix=".h05-r2-dialogue-only-", suffix=".mp4", dir=videos
    )
    os.close(handle)
    temp = Path(name)
    try:
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
            "-i", str(master), "-filter_complex", dialogue_only_filtergraph(),
            "-map", "0:v:0", "-map", "[voice]", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{length:.3f}", "-movflags", "+faststart", str(temp),
        ]
        try:
            subprocess.run(
                cmd, check=True, capture_output=True, text=True, timeout=185
            )
        except subprocess.CalledProcessError as error:
            raise ValueError(
                "FFmpeg dialogue-only mix failed: " + (error.stderr or "")[-800:]
            ) from error
        actual = inspect(temp)
        outvideo = [x for x in actual.get("streams", [])
                    if x.get("codec_type") == "video"]
        outaudio = [x for x in actual.get("streams", [])
                    if x.get("codec_type") == "audio"]
        elapsed = float(actual.get("format", {}).get("duration") or 0)
        if (len(outvideo) != 1 or len(outaudio) != 1
                or outvideo[0].get("codec_name") != "h264"
                or outaudio[0].get("codec_name") != "aac"
                or abs(elapsed - length) > 0.14):
            raise ValueError("Dialogue-only H05 r2 output metadata mismatch")
        # P06: output AAC must be really silent in explicitly non-dialogue
        # fight region, but decoded speech must still be present.
        quiet_peak = max(sample_pcm_peak(temp, 29.2), sample_pcm_peak(temp, 38.2))
        voice_peak = sample_pcm_peak(temp, 1.1, 0.45)
        if quiet_peak > 16:
            raise ValueError("New H05 video still has sound in no-dialogue region")
        if voice_peak < 100:
            raise ValueError("Original dub unexpectedly silent during dialogue")
        digest = sha256(temp)
        muted_seconds = round(
            length - sum(end - start for start, end in SPEECH_WINDOWS), 3
        )
        result = {
            "status": "WINDOWS_H05_ORIGINAL_R2_DIALOGUE_ONLY_REVIEW_NOT_OWNER_APPROVED",
            "sourceRelativePath": "generated/videos/" + SOURCE_NAME,
            "sourceSha256": SOURCE_SHA256,
            "sourcePlan": RENDER_PLAN_REPO_PATH,
            "renderedRelativePath": "generated/videos/" + OUTPUT_NAME,
            "renderedSha256": digest,
            "sourceAlignedDialogueWordCount": SOURCE_WORD_COUNT,
            "speechIslands": [list(pair) for pair in SPEECH_WINDOWS],
            "speechProtectedPreRollSeconds": PROTECTION_PRE_ROLL_SECONDS,
            "speechProtectedPostRollSeconds": PROTECTION_POST_ROLL_SECONDS,
            "gainRampSeconds": RAMP_SECONDS,
            "approximateFullyMutedSeconds": muted_seconds,
            "trueStemSeparation": False,
            "originalFightAudioMutedWhenNoDub": True,
            "originalEnglishDubPreservedInsideDialogueWindows": True,
            "externalMusicAdded": False,
            "oldQuietGapsReviewAndRoomlostPreviewsPreserved": True,
            "originalSourceMasterPreserved": True,
            "videoCodecCopied": True,
            "outputDurationSeconds": round(elapsed, 3),
            "output1080Square": True,
            "decodedAuditSilentFightWindowPeakPcm16": quiet_peak,
            "decodedAuditDialogueWindowPeakPcm16": voice_peak,
            "youtubeUploaded": False,
        }
        os.link(temp, dest)
        try:
            with sidecar.open("x", encoding="utf-8") as fh:
                json.dump(result, fh, indent=2, sort_keys=True)
                fh.write("\n")
        except Exception:
            dest.unlink(missing_ok=True)
            raise
        if sha256(dest) != digest or sha256(master) != SOURCE_SHA256:
            raise ValueError("H05 original SHA and new output hash readback failed")
        return result
    finally:
        temp.unlink(missing_ok=True)
