from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import re
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .anime_shot_analyzer import analyze_shots, sample_visual_context
from .main import (
    complete_media_task,
    fail_media_task,
    probe_local_episode,
    remaster_video_audio_two_pass,
    run_command,
    start_media_task,
)
from .whisperx_transcriber import source_fingerprint, transcribe_aligned


router = APIRouter()

ArtifactType = Literal["ANALYSIS_PROXY", "GENERATED_VIDEO", "FINISH_BENCHMARK", "FINISH_MASTER"]

ANALYSIS_PROXY_ROOT = Path(
    os.getenv("ANALYSIS_PROXY_ROOT", "/app/analysis-proxy")
).resolve()
GENERATED_VIDEO_ROOT = (
    Path(os.getenv("MEDIA_ROOT", "/app/generated")).resolve()
    / "videos"
).resolve()
FINISH_BENCHMARK_ROOT = (
    Path(os.getenv("MEDIA_ROOT", "/app/generated")).resolve()
    / "finish-benchmarks"
).resolve()
FINISH_MASTER_ROOT = (
    Path(os.getenv("MEDIA_ROOT", "/app/generated")).resolve()
    / "finish-masters"
).resolve()
REVIEW_AUDIO_CACHE_ROOT = Path(
    os.getenv(
        "REVIEW_AUDIO_CACHE_ROOT",
        str(
            Path(os.getenv("MEDIA_ROOT", "/app/generated")).resolve()
            / "review-audio-cache"
        ),
    )
).resolve()
REVIEW_AUDIO_CACHE_VERSION = "v1"

SUPPORTED_VIDEO_SUFFIXES = {
    ".mp4",
    ".mkv",
    ".mov",
    ".webm",
}


class ReviewArtifactRef(BaseModel):
    artifactType: ArtifactType
    artifactId: str = Field(min_length=1, max_length=255)


class ReviewArtifactListRequest(BaseModel):
    artifactType: ArtifactType
    limit: int = Field(default=100, ge=1, le=500)


class ReviewArtifactMetadata(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    fullSha256: str | None = None  # whole-file hash; fingerprint alone is not integrity proof
    sizeBytes: int
    durationSeconds: float
    width: int
    height: int
    frameRate: str
    audioPresent: bool
    # Diagnostic video/audio PTS fields (read-only). These must not be confused
    # with accurate scene trim durations when streams begin after t=0.
    videoStreamStartSeconds: float | None = None
    videoStreamDurationSeconds: float | None = None
    audioStreamStartSeconds: float | None = None
    audioStreamDurationSeconds: float | None = None


class ReviewAudioTimingGap(BaseModel):
    packetIndex: int
    previousEndSeconds: float
    nextStartSeconds: float
    gapSeconds: float


class ReviewAudioPacketDurationOutlier(BaseModel):
    packetIndex: int
    ptsSeconds: float | None
    packetDurationSeconds: float
    expectedFrameDurationSeconds: float
    excessDurationSeconds: float
    decodedFrameSamples: int | None = None


class ReviewAudioPacketTimingResponse(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    codecName: str
    sampleRate: int
    packetCount: int
    firstPacketPtsSeconds: float | None
    lastPacketPtsSeconds: float | None
    lastPacketEndSeconds: float | None
    encoderSkipSamples: int
    encoderDiscardPaddingSamples: int
    decodedFrameCount: int
    decodedSampleCount: int
    decodedSampleDurationSeconds: float
    firstDecodedPtsSeconds: float | None
    lastDecodedEndSeconds: float | None
    packetDurationSumSeconds: float
    expectedAacPacketDurationSeconds: float | None
    durationOutlierCount: int
    durationOutlierTotalExcessSeconds: float
    topDurationOutliers: list[ReviewAudioPacketDurationOutlier]
    positiveGapCount: int
    negativeOverlapCount: int
    totalPositiveGapSeconds: float
    totalNegativeOverlapSeconds: float
    topPacketGaps: list[ReviewAudioTimingGap]
    tailWindowStartSeconds: float | None = None
    tailWindowEndSeconds: float | None = None
    tailWindowMeanDb: float | None = None
    precedingWindowMeanDb: float | None = None
    tailWindowSilent: bool | None = None
    # Packet/container duration is not necessarily the number of valid,
    # decoded audio samples. Neither value proves audible speech content.


class ReviewArtifactListResponse(BaseModel):
    artifactType: ArtifactType
    artifacts: list[ReviewArtifactMetadata]


class ReviewLoudnessResponse(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    integratedLufs: float
    loudnessRangeLu: float
    truePeakDbtp: float
    thresholdLufs: float


class ReviewMasteringPreviewResponse(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    inputIntegratedLufs: float
    inputLoudnessRangeLu: float
    inputTruePeakDbtp: float
    outputIntegratedLufs: float
    outputLoudnessRangeLu: float
    outputTruePeakDbtp: float


class ReviewFramesRequest(ReviewArtifactRef):
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
    maxSamples: int = Field(default=8, ge=1, le=60)
    # Optional smaller read-only thumbnails prevent GitHub control comment
    # truncation on complex vertical frames; original media is untouched.
    maxWidth: int | None = Field(default=None, ge=240, le=720)


class ReviewFrameSample(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    shotStartTimeSeconds: float
    shotEndTimeSeconds: float
    sampleTimeSeconds: float
    mimeType: str
    base64Data: str


class ReviewFramesResponse(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    startTimeSeconds: float
    endTimeSeconds: float
    samples: list[ReviewFrameSample]


class ReviewAudioClipRequest(ReviewArtifactRef):
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)


class ReviewAudioClipResponse(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    startTimeSeconds: float
    endTimeSeconds: float
    mimeType: str
    base64Data: str


class ReviewAudioTranscriptRequest(ReviewArtifactRef):
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
    language: str = Field(default="en", min_length=2, max_length=16)
    verificationModel: str = Field(
        default="large-v3",
        min_length=1,
        max_length=128,
    )


class ReviewFullAudioTranscriptRequest(ReviewArtifactRef):
    language: str = Field(default="en", min_length=2, max_length=16)
    verificationModel: str = Field(
        default="large-v3",
        min_length=1,
        max_length=128,
    )


class ReviewAudioWord(BaseModel):
    wordIndex: int
    text: str
    startTimeSeconds: float
    endTimeSeconds: float
    confidence: float | None


class ReviewAudioTranscriptResponse(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    startTimeSeconds: float
    endTimeSeconds: float
    language: str
    model: str
    text: str
    words: list[ReviewAudioWord]
    cacheHit: bool = False


class ReviewShotRange(BaseModel):
    sceneOrder: int
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)


class ReviewShotsRequest(ReviewArtifactRef):
    scenes: list[ReviewShotRange] = Field(
        min_length=1,
        max_length=30,
    )


class ReviewShotEdit(BaseModel):
    sceneOrder: int
    startTimeSeconds: float
    endTimeSeconds: float
    framing: str
    motion: str
    faceCount: int
    focusX: float | None
    confidence: float | None


class ReviewShotsResponse(BaseModel):
    artifactType: ArtifactType
    artifactId: str
    artifactFingerprint: str
    edits: list[ReviewShotEdit]


def _artifact_root(artifact_type: ArtifactType) -> Path:
    if artifact_type == "ANALYSIS_PROXY":
        return ANALYSIS_PROXY_ROOT
    if artifact_type == "GENERATED_VIDEO":
        return GENERATED_VIDEO_ROOT
    if artifact_type == "FINISH_BENCHMARK":
        return FINISH_BENCHMARK_ROOT
    if artifact_type == "FINISH_MASTER":
        return FINISH_MASTER_ROOT
    raise HTTPException(
        status_code=400,
        detail=f"Unsupported review artifact type: {artifact_type}",
    )


def resolve_review_artifact(
    artifact_type: ArtifactType,
    artifact_id: str,
) -> Path:
    normalized = (artifact_id or "").strip()
    if not normalized:
        raise HTTPException(
            status_code=400,
            detail="artifactId is required",
        )

    candidate_name = Path(normalized)

    if artifact_type == "FINISH_BENCHMARK":
        if (
            candidate_name.is_absolute()
            or ".." in candidate_name.parts
            or not candidate_name.parts
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Finish benchmark artifactId must be a relative "
                    "path inside the approved benchmark root"
                ),
            )
    elif (
        candidate_name.name != normalized
        or "/" in normalized
        or "\\" in normalized
        or ".." in normalized
    ):
        raise HTTPException(
            status_code=400,
            detail="artifactId must be a file name, not a path",
        )

    if candidate_name.suffix.lower() not in SUPPORTED_VIDEO_SUFFIXES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported review artifact container",
        )

    if (
        artifact_type == "ANALYSIS_PROXY"
        and not normalized.startswith("anime-analysis-")
    ):
        raise HTTPException(
            status_code=400,
            detail="Analysis proxy artifactId must use the anime-analysis-* name",
        )

    root = _artifact_root(artifact_type).resolve()
    resolved = (root / normalized).resolve()

    try:
        resolved.relative_to(root)
    except ValueError as exception:
        raise HTTPException(
            status_code=400,
            detail="Review artifact escapes its approved root",
        ) from exception

    if not resolved.exists() or not resolved.is_file():
        raise HTTPException(
            status_code=404,
            detail="Review artifact was not found",
        )

    return resolved


def _metadata_for(
    artifact_type: ArtifactType,
    artifact_id: str,
    path: Path | None = None,
    include_full_sha256: bool = False,
) -> ReviewArtifactMetadata:
    resolved = path or resolve_review_artifact(
        artifact_type,
        artifact_id,
    )
    probe = probe_local_episode(resolved)
    streams = probe.get("streams") or []
    video = next(
        (
            stream
            for stream in streams
            if stream.get("codec_type") == "video"
        ),
        None,
    )
    if video is None:
        raise HTTPException(
            status_code=422,
            detail="Review artifact contains no video stream",
        )

    duration = float(
        (probe.get("format") or {}).get("duration") or 0.0
    )
    if duration <= 0:
        raise HTTPException(
            status_code=422,
            detail="Review artifact duration is unavailable",
        )

    audio = next(
        (stream for stream in streams if stream.get("codec_type") == "audio"),
        None,
    )

    def _stream_seconds(stream: dict | None, field: str) -> float | None:
        if not stream or stream.get(field) in (None, "N/A"):
            return None
        try:
            parsed = float(stream[field])
            return parsed if math.isfinite(parsed) else None
        except (ValueError, TypeError, OverflowError):
            return None

    # Full-content SHA is an explicit release-proof field for generated Shorts.
    # Only hash approved generated-video paths; large analysis proxies and other
    # artifact types retain the light fingerprint-only behavior.
    full_sha256 = None
    if artifact_type == "GENERATED_VIDEO" and include_full_sha256:
        sha = hashlib.sha256()
        with resolved.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                sha.update(chunk)
        full_sha256 = sha.hexdigest()

    return ReviewArtifactMetadata(
        artifactType=artifact_type,
        artifactId=artifact_id,
        artifactFingerprint=source_fingerprint(resolved),
        fullSha256=full_sha256,
        sizeBytes=resolved.stat().st_size,
        durationSeconds=round(duration, 3),
        width=int(video.get("width") or 0),
        height=int(video.get("height") or 0),
        frameRate=str(video.get("r_frame_rate") or ""),
        audioPresent=audio is not None,
        videoStreamStartSeconds=_stream_seconds(video, "start_time"),
        videoStreamDurationSeconds=_stream_seconds(video, "duration"),
        audioStreamStartSeconds=_stream_seconds(audio, "start_time"),
        audioStreamDurationSeconds=_stream_seconds(audio, "duration"),
    )


def _review_audio_cache_path(
    metadata: ReviewArtifactMetadata,
    language: str,
    verification_model: str,
) -> Path:
    REVIEW_AUDIO_CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    key = "|".join(
        (
            REVIEW_AUDIO_CACHE_VERSION,
            metadata.artifactFingerprint,
            language.strip().lower(),
            verification_model.strip(),
        )
    )
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return (REVIEW_AUDIO_CACHE_ROOT / f"{digest}.json").resolve()


def _load_full_review_audio_cache(
    metadata: ReviewArtifactMetadata,
    language: str,
    verification_model: str,
) -> ReviewAudioTranscriptResponse | None:
    cache_path = _review_audio_cache_path(
        metadata,
        language,
        verification_model,
    )
    if not cache_path.is_file():
        return None
    try:
        response = ReviewAudioTranscriptResponse.model_validate_json(
            cache_path.read_text(encoding="utf-8")
        )
    except Exception:
        return None

    if (
        response.artifactFingerprint != metadata.artifactFingerprint
        or response.artifactId != metadata.artifactId
        or response.language.lower() != language.strip().lower()
        or response.model != verification_model.strip()
        or abs(response.startTimeSeconds) > 0.050
        or abs(response.endTimeSeconds - metadata.durationSeconds) > 0.100
    ):
        return None

    return response.model_copy(update={"cacheHit": True})


def _save_full_review_audio_cache(
    metadata: ReviewArtifactMetadata,
    language: str,
    verification_model: str,
    response: ReviewAudioTranscriptResponse,
) -> None:
    cache_path = _review_audio_cache_path(
        metadata,
        language,
        verification_model,
    )
    temporary = cache_path.with_suffix(".tmp.json")
    temporary.write_text(
        response.model_copy(update={"cacheHit": False}).model_dump_json(
            indent=2
        ),
        encoding="utf-8",
    )
    temporary.replace(cache_path)


def _window_from_full_review_cache(
    cached: ReviewAudioTranscriptResponse,
    start: float,
    end: float,
) -> ReviewAudioTranscriptResponse:
    words = [
        word
        for word in cached.words
        if (
            word.endTimeSeconds >= start
            and word.startTimeSeconds < end
        )
    ]
    return ReviewAudioTranscriptResponse(
        artifactType=cached.artifactType,
        artifactId=cached.artifactId,
        artifactFingerprint=cached.artifactFingerprint,
        startTimeSeconds=start,
        endTimeSeconds=end,
        language=cached.language,
        model=cached.model,
        text=" ".join(word.text for word in words),
        words=words,
        cacheHit=True,
    )


def _validate_range(
    start_time_seconds: float,
    end_time_seconds: float,
    duration_seconds: float,
) -> None:
    if end_time_seconds <= start_time_seconds:
        raise HTTPException(
            status_code=400,
            detail="endTimeSeconds must be greater than startTimeSeconds",
        )
    if start_time_seconds >= duration_seconds:
        raise HTTPException(
            status_code=400,
            detail="startTimeSeconds is outside the review artifact",
        )
    if end_time_seconds > duration_seconds + 0.050:
        raise HTTPException(
            status_code=400,
            detail=(
                "endTimeSeconds exceeds review artifact duration "
                f"({duration_seconds:.3f}s)"
            ),
        )


@router.post(
    "/api/v1/media/review/artifacts",
    response_model=ReviewArtifactListResponse,
)
def list_review_artifacts(
    request: ReviewArtifactListRequest,
):
    task_type = "REVIEW_ARTIFACT_LIST"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        limit=request.limit,
    )

    try:
        root = _artifact_root(request.artifactType)
        if not root.exists():
            response = ReviewArtifactListResponse(
                artifactType=request.artifactType,
                artifacts=[],
            )
            complete_media_task(
                task_id,
                task_type,
                task_started_at,
                artifactType=request.artifactType,
                artifactCount=0,
            )
            return response

        candidates = [
            path
            for path in root.iterdir()
            if (
                path.is_file()
                and path.suffix.lower() in SUPPORTED_VIDEO_SUFFIXES
                and (
                    request.artifactType != "ANALYSIS_PROXY"
                    or path.name.startswith("anime-analysis-")
                )
            )
        ]
        candidates.sort(
            key=lambda path: path.stat().st_mtime_ns,
            reverse=True,
        )

        artifacts: list[ReviewArtifactMetadata] = []
        for path in candidates[: request.limit]:
            try:
                artifacts.append(
                    _metadata_for(
                        request.artifactType,
                        path.name,
                        path,
                    )
                )
            except Exception:
                # A partial/corrupt artifact must not make discovery of all other
                # valid review artifacts fail.
                continue

        response = ReviewArtifactListResponse(
            artifactType=request.artifactType,
            artifacts=artifacts,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactCount=len(artifacts),
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


@router.post(
    "/api/v1/media/review/metadata",
    response_model=ReviewArtifactMetadata,
)
def review_artifact_metadata(
    request: ReviewArtifactRef,
):
    task_type = "REVIEW_ARTIFACT_METADATA"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        artifactId=request.artifactId,
    )

    try:
        response = _metadata_for(
            request.artifactType,
            request.artifactId,
            include_full_sha256=True,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            sizeBytes=response.sizeBytes,
            durationSeconds=response.durationSeconds,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


def _parse_loudnorm_analysis(stderr_text: str) -> dict[str, float]:
    text = stderr_text or ""
    end = text.rfind("}")
    start = text.rfind("{", 0, end + 1)
    if start < 0 or end <= start:
        raise HTTPException(
            status_code=500,
            detail="FFmpeg loudnorm analysis did not return JSON",
        )

    try:
        payload = json.loads(text[start : end + 1])
        return {
            "integratedLufs": float(payload["input_i"]),
            "loudnessRangeLu": float(payload["input_lra"]),
            "truePeakDbtp": float(payload["input_tp"]),
            "thresholdLufs": float(payload["input_thresh"]),
        }
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exception:
        raise HTTPException(
            status_code=500,
            detail="FFmpeg loudnorm analysis returned invalid metrics",
        ) from exception


def _optional_probe_float(value: object) -> float | None:
    try:
        parsed = float(value)
        return parsed if math.isfinite(parsed) else None
    except (TypeError, ValueError, OverflowError):
        return None


def _summarize_audio_packet_timing(
    metadata: ReviewArtifactMetadata,
    packets_probe: dict,
    frames_probe: dict,
) -> ReviewAudioPacketTimingResponse:
    streams = packets_probe.get("streams") or []
    audio_stream = streams[0] if streams else {}
    codec = str(audio_stream.get("codec_name") or "")
    try:
        sample_rate = int(audio_stream.get("sample_rate") or 0)
    except (TypeError, ValueError):
        sample_rate = 0
    if not codec or sample_rate <= 0:
        raise HTTPException(status_code=422, detail="Audio codec/sample rate unavailable")
    packets = packets_probe.get("packets") or []
    frames = frames_probe.get("frames") or []
    if not packets or not frames:
        raise HTTPException(status_code=422, detail="Audio packet/frame timing unavailable")

    skip_samples = 0
    discard_samples = 0
    for packet in packets:
        for side_data in packet.get("side_data_list") or []:
            if side_data.get("side_data_type") == "Skip Samples":
                skip_samples += max(0, int(side_data.get("skip_samples") or 0))
                discard_samples += max(0, int(side_data.get("discard_padding") or 0))

    # Inspect packet PTS continuity rather than treating AAC packet count
    # times frame duration as wall-clock duration.
    packet_durations = [
        _optional_probe_float(packet.get("duration_time")) or 0.0
        for packet in packets
    ]
    packet_duration_sum = sum(packet_durations)
    # AAC-LC usually encodes 1024 decoded PCM samples per access unit;
    # compare each packet with the *actual* decoded frame sample count when
    # available. This is only an accounting diagnostic, never a trim target.
    expected_aac_duration = 1024 / sample_rate if codec == "aac" else None
    duration_outliers: list[ReviewAudioPacketDurationOutlier] = []
    duration_outlier_excess = 0.0
    if expected_aac_duration is not None:
        for index, packet in enumerate(packets):
            actual = _optional_probe_float(packet.get("duration_time"))
            if actual is None:
                continue
            # Decimal FFprobe output can differ by several microseconds.
            excess = actual - expected_aac_duration
            if abs(excess) <= 0.0001:
                continue
            duration_outlier_excess += excess
            frame_samples = (
                max(0, int(frames[index].get("nb_samples") or 0))
                if index < len(frames) else None
            )
            duration_outliers.append(ReviewAudioPacketDurationOutlier(
                packetIndex=index,
                ptsSeconds=_optional_probe_float(packet.get("pts_time")),
                packetDurationSeconds=round(actual, 6),
                expectedFrameDurationSeconds=round(expected_aac_duration, 6),
                excessDurationSeconds=round(excess, 6),
                decodedFrameSamples=frame_samples,
            ))
    top_duration_outliers = sorted(
        duration_outliers,
        key=lambda value: abs(value.excessDurationSeconds),
        reverse=True,
    )[:12]
    gaps: list[ReviewAudioTimingGap] = []
    positive_count = 0
    negative_count = 0
    total_positive = 0.0
    total_negative = 0.0
    for index in range(1, len(packets)):
        preceding_pts = _optional_probe_float(packets[index - 1].get("pts_time"))
        next_pts = _optional_probe_float(packets[index].get("pts_time"))
        if preceding_pts is None or next_pts is None:
            continue
        previous_end = preceding_pts + packet_durations[index - 1]
        gap = next_pts - previous_end
        # FFprobe's decimal timestamps are rounded to microseconds.
        if abs(gap) <= 0.00001:
            continue
        if gap > 0:
            positive_count += 1
            total_positive += gap
        else:
            negative_count += 1
            total_negative += -gap
        gaps.append(ReviewAudioTimingGap(
            packetIndex=index,
            previousEndSeconds=round(previous_end, 6),
            nextStartSeconds=round(next_pts, 6),
            gapSeconds=round(gap, 6),
        ))
    top_gaps = sorted(
        gaps,
        key=lambda value: abs(value.gapSeconds),
        reverse=True,
    )[:8]

    first = packets[0]
    last = packets[-1]
    last_pts = _optional_probe_float(last.get("pts_time"))
    last_duration = _optional_probe_float(last.get("duration_time"))
    sample_count = sum(max(0, int(frame.get("nb_samples") or 0)) for frame in frames)
    decoded_pts = [
        _optional_probe_float(frame.get("best_effort_timestamp_time", frame.get("pts_time")))
        for frame in frames
    ]
    first_decoded = next((value for value in decoded_pts if value is not None), None)
    last_decoded = decoded_pts[-1] if decoded_pts else None
    last_decoded_samples = max(0, int(frames[-1].get("nb_samples") or 0))
    return ReviewAudioPacketTimingResponse(
        artifactType=metadata.artifactType,
        artifactId=metadata.artifactId,
        artifactFingerprint=metadata.artifactFingerprint,
        codecName=codec,
        sampleRate=sample_rate,
        packetCount=len(packets),
        firstPacketPtsSeconds=_optional_probe_float(first.get("pts_time")),
        lastPacketPtsSeconds=last_pts,
        lastPacketEndSeconds=(
            last_pts + last_duration
            if last_pts is not None and last_duration is not None
            else None
        ),
        encoderSkipSamples=skip_samples,
        encoderDiscardPaddingSamples=discard_samples,
        decodedFrameCount=len(frames),
        decodedSampleCount=sample_count,
        decodedSampleDurationSeconds=sample_count / sample_rate,
        firstDecodedPtsSeconds=first_decoded,
        lastDecodedEndSeconds=(
            last_decoded + last_decoded_samples / sample_rate
            if last_decoded is not None else None
        ),
        packetDurationSumSeconds=packet_duration_sum,
        expectedAacPacketDurationSeconds=expected_aac_duration,
        durationOutlierCount=len(duration_outliers),
        durationOutlierTotalExcessSeconds=duration_outlier_excess,
        topDurationOutliers=top_duration_outliers,
        positiveGapCount=positive_count,
        negativeOverlapCount=negative_count,
        totalPositiveGapSeconds=total_positive,
        totalNegativeOverlapSeconds=total_negative,
        topPacketGaps=top_gaps,
    )


def _read_tail_mean_volume_db(
    path: Path,
    start_seconds: float,
    duration_seconds: float,
) -> tuple[float | None, bool]:
    # A bounded decode-only acoustic-energy measurement. This identifies
    # silence/relative loudness, NOT lexical accuracy or audible phonemes.
    result = run_command(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
            "-ss", f"{start_seconds:.6f}",
            "-t", f"{duration_seconds:.6f}",
            "-map", "0:a:0", "-vn", "-af", "volumedetect",
            "-f", "null", "-",
        ],
        "INSPECT BOUNDED AAC TAIL ENERGY",
    )
    import re
    matches = re.findall(
        r"mean_volume:\s*(-?inf|-?[0-9]+(?:\.[0-9]+)?)\s*dB",
        result.stderr or "",
        flags=re.IGNORECASE,
    )
    if not matches:
        raise HTTPException(status_code=502, detail="AAC tail energy unavailable")
    value = matches[-1].lower()
    if value == "-inf":
        return None, True
    return float(value), False


@router.post(
    "/api/v1/media/review/audio-packet-timing",
    response_model=ReviewAudioPacketTimingResponse,
)
def review_audio_packet_timing(request: ReviewArtifactRef):
    """Inspect one approved Short (<=180s) without modifying its media."""
    if request.artifactType != "GENERATED_VIDEO":
        raise HTTPException(status_code=400, detail="Generated videos only")
    path = resolve_review_artifact(request.artifactType, request.artifactId)
    metadata = _metadata_for(request.artifactType, request.artifactId, path)
    if not metadata.audioPresent or metadata.durationSeconds > 180:
        raise HTTPException(
            status_code=422,
            detail="A <=180-second generated video with audio is required",
        )
    packet_result = run_command(
        [
            "ffprobe", "-v", "error", "-select_streams", "a:0",
            "-show_packets", "-show_streams",
            "-show_entries",
            "stream=codec_name,sample_rate:packet=pts_time,duration_time:"
            "packet_side_data=side_data_type,skip_samples,discard_padding",
            "-of", "json", str(path),
        ],
        "READ BOUNDED SOURCE AUDIO PACKET TIMING",
    )
    frame_result = run_command(
        [
            "ffprobe", "-v", "error", "-select_streams", "a:0",
            "-show_frames",
            "-show_entries", "frame=pts_time,best_effort_timestamp_time,nb_samples",
            "-of", "json", str(path),
        ],
        "READ BOUNDED SOURCE AUDIO DECODED SAMPLE TIMING",
    )
    try:
        packet_probe = json.loads(packet_result.stdout)
        frame_probe = json.loads(frame_result.stdout)
    except (ValueError, TypeError) as exception:
        raise HTTPException(status_code=502, detail="Invalid audio packet diagnostics") from exception
    summary = _summarize_audio_packet_timing(metadata, packet_probe, frame_probe)
    packet_end = summary.lastPacketEndSeconds
    if packet_end is not None and packet_end > 0.4:
        tail_end = min(metadata.durationSeconds, packet_end)
        tail_start = tail_end - 0.2
        previous_start = tail_start - 0.2
        if previous_start >= 0:
            tail_db, tail_silent = _read_tail_mean_volume_db(
                path, tail_start, 0.2,
            )
            prior_db, _ = _read_tail_mean_volume_db(
                path, previous_start, 0.2,
            )
            summary.tailWindowStartSeconds = round(tail_start, 6)
            summary.tailWindowEndSeconds = round(tail_end, 6)
            summary.tailWindowMeanDb = tail_db
            summary.precedingWindowMeanDb = prior_db
            summary.tailWindowSilent = tail_silent
    return summary


@router.post(
    "/api/v1/media/review/loudness",
    response_model=ReviewLoudnessResponse,
)
def review_artifact_loudness(
    request: ReviewArtifactRef,
):
    task_type = "REVIEW_ARTIFACT_LOUDNESS"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        artifactId=request.artifactId,
    )

    try:
        path = resolve_review_artifact(
            request.artifactType,
            request.artifactId,
        )
        metadata = _metadata_for(
            request.artifactType,
            request.artifactId,
            path,
        )
        if not metadata.audioPresent:
            raise HTTPException(
                status_code=422,
                detail="Review artifact contains no audio stream",
            )

        result = run_command(
            [
                "ffmpeg",
                "-hide_banner",
                "-nostats",
                "-i",
                str(path),
                "-map",
                "0:a:0",
                "-vn",
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                "-f",
                "null",
                "-",
            ],
            "MEASURE REVIEW ARTIFACT LOUDNESS",
        )
        metrics = _parse_loudnorm_analysis(result.stderr)

        response = ReviewLoudnessResponse(
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            **metrics,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            integratedLufs=response.integratedLufs,
            truePeakDbtp=response.truePeakDbtp,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


@router.post(
    "/api/v1/media/review/mastering-preview",
    response_model=ReviewMasteringPreviewResponse,
)
def review_artifact_mastering_preview(
    request: ReviewArtifactRef,
):
    task_type = "REVIEW_ARTIFACT_MASTERING_PREVIEW"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        artifactId=request.artifactId,
    )

    work_dir: Path | None = None
    try:
        if request.artifactType != "GENERATED_VIDEO":
            raise HTTPException(
                status_code=400,
                detail="Mastering preview requires GENERATED_VIDEO",
            )

        path = resolve_review_artifact(
            request.artifactType,
            request.artifactId,
        )
        metadata = _metadata_for(
            request.artifactType,
            request.artifactId,
            path,
        )
        if not metadata.audioPresent:
            raise HTTPException(
                status_code=422,
                detail="Review artifact contains no audio stream",
            )

        work_dir = Path(
            tempfile.mkdtemp(
                prefix=f"review-mastering-{uuid.uuid4().hex[:12]}-",
            )
        )
        preview_path = work_dir / "mastered-preview.mp4"
        input_metrics, output_metrics = remaster_video_audio_two_pass(
            path,
            preview_path,
        )

        response = ReviewMasteringPreviewResponse(
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            inputIntegratedLufs=input_metrics["input_i"],
            inputLoudnessRangeLu=input_metrics["input_lra"],
            inputTruePeakDbtp=input_metrics["input_tp"],
            outputIntegratedLufs=output_metrics["input_i"],
            outputLoudnessRangeLu=output_metrics["input_lra"],
            outputTruePeakDbtp=output_metrics["input_tp"],
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            inputIntegratedLufs=response.inputIntegratedLufs,
            outputIntegratedLufs=response.outputIntegratedLufs,
            outputTruePeakDbtp=response.outputTruePeakDbtp,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
    finally:
        if work_dir is not None:
            shutil.rmtree(work_dir, ignore_errors=True)


def _review_frame_thumbnail(encoded_jpeg: str, max_width: int | None) -> str:
    """Downsize only the returned QA JPEG, never the saved video artifact."""
    if max_width is None:
        return encoded_jpeg
    import cv2
    import numpy as np

    frame = cv2.imdecode(
        np.frombuffer(base64.b64decode(encoded_jpeg), dtype=np.uint8),
        cv2.IMREAD_COLOR,
    )
    if frame is None:
        raise HTTPException(status_code=502, detail="Unable to decode review JPEG")
    height, width = frame.shape[:2]
    if width > max_width:
        frame = cv2.resize(
            frame,
            (max_width, max(1, round(height * max_width / width))),
            interpolation=cv2.INTER_AREA,
        )
    ok, thumbnail = cv2.imencode(
        ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 70],
    )
    if not ok:
        raise HTTPException(status_code=502, detail="Unable to encode review JPEG")
    return base64.b64encode(thumbnail.tobytes()).decode("ascii")


@router.post(
    "/api/v1/media/review/frames",
    response_model=ReviewFramesResponse,
)
def review_artifact_frames(
    request: ReviewFramesRequest,
):
    task_type = "REVIEW_ARTIFACT_FRAMES"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        artifactId=request.artifactId,
        startTimeSeconds=request.startTimeSeconds,
        endTimeSeconds=request.endTimeSeconds,
        maxSamples=request.maxSamples,
        maxWidth=request.maxWidth,
    )

    try:
        path = resolve_review_artifact(
            request.artifactType,
            request.artifactId,
        )
        metadata = _metadata_for(
            request.artifactType,
            request.artifactId,
            path,
        )
        _validate_range(
            request.startTimeSeconds,
            request.endTimeSeconds,
            metadata.durationSeconds,
        )

        samples = sample_visual_context(
            path,
            request.startTimeSeconds,
            request.endTimeSeconds,
            request.maxSamples,
        )

        response = ReviewFramesResponse(
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            startTimeSeconds=request.startTimeSeconds,
            endTimeSeconds=request.endTimeSeconds,
            samples=[
                ReviewFrameSample(
                    artifactType=request.artifactType,
                    artifactId=request.artifactId,
                    artifactFingerprint=metadata.artifactFingerprint,
                    shotStartTimeSeconds=sample.shot_start_time_seconds,
                    shotEndTimeSeconds=sample.shot_end_time_seconds,
                    sampleTimeSeconds=sample.sample_time_seconds,
                    mimeType=sample.mime_type,
                    base64Data=_review_frame_thumbnail(
                        sample.base64_data, request.maxWidth
                    ),
                )
                for sample in samples
            ],
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            sampleCount=len(response.samples),
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise


@router.post(
    "/api/v1/media/review/audio",
    response_model=ReviewAudioClipResponse,
)
def review_artifact_audio(
    request: ReviewAudioClipRequest,
):
    task_type = "REVIEW_ARTIFACT_AUDIO"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        artifactId=request.artifactId,
        startTimeSeconds=request.startTimeSeconds,
        endTimeSeconds=request.endTimeSeconds,
    )

    work_dir: Path | None = None
    try:
        if request.artifactType != "ANALYSIS_PROXY":
            raise HTTPException(
                status_code=400,
                detail="Audio review requires ANALYSIS_PROXY",
            )

        path = resolve_review_artifact(
            request.artifactType,
            request.artifactId,
        )
        metadata = _metadata_for(
            request.artifactType,
            request.artifactId,
            path,
        )
        if not metadata.audioPresent:
            raise HTTPException(
                status_code=422,
                detail="Analysis proxy contains no audio stream",
            )

        start = round(float(request.startTimeSeconds), 3)
        end = round(float(request.endTimeSeconds), 3)
        _validate_range(start, end, metadata.durationSeconds)
        duration = round(end - start, 3)

        work_dir = Path(
            tempfile.mkdtemp(
                prefix=f"review-audio-clip-{uuid.uuid4().hex[:12]}-",
            )
        )
        audio_path = work_dir / "proxy-audio.mp3"
        run_command(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                f"{start:.3f}",
                "-i",
                str(path),
                "-t",
                f"{duration:.3f}",
                "-map",
                "0:a:0",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "64k",
                str(audio_path),
            ],
            "EXTRACT ANALYSIS PROXY AUDIO FOR DIRECT CAPTION REVIEW",
        )
        if not audio_path.is_file() or audio_path.stat().st_size == 0:
            raise HTTPException(
                status_code=500,
                detail="Audio review clip was not created",
            )

        response = ReviewAudioClipResponse(
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            startTimeSeconds=start,
            endTimeSeconds=end,
            mimeType="audio/mpeg",
            base64Data=base64.b64encode(audio_path.read_bytes()).decode("ascii"),
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            startTimeSeconds=start,
            endTimeSeconds=end,
            sizeBytes=audio_path.stat().st_size,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
    finally:
        if work_dir is not None:
            shutil.rmtree(work_dir, ignore_errors=True)



def _safe_audio_review_failure(error: Exception) -> HTTPException:
    """Expose bounded non-secret WhisperX failure diagnostics to control-agent.

    Previously both full and short lexical reviews swallowed all exception
    detail into bare HTTP500, causing expensive blind retrials. This keeps
    original failures in media logs and sends only a sanitized classification.
    Successful reviews and cache behavior are unchanged.
    """
    if isinstance(error, HTTPException):
        return error
    raw = str(error)
    marker = re.search(r"childReturnCode=(-?\d+)", raw)
    exit_code = int(marker.group(1)) if marker else None
    lowered = raw.lower()
    if "subprocess exited without writing" in lowered:
        category = "ASR_CHILD_NO_RESULT"
    elif "subprocess exceeded" in lowered:
        category = "ASR_CHILD_TIMEOUT"
    elif "no timed words" in lowered:
        category = "ASR_NO_TIMED_WORDS"
    elif "cuda out of memory" in lowered or "out of memory" in lowered:
        category = "ASR_MEMORY_EXHAUSTED"
    elif "model.bin" in lowered or "failed to read a buffer" in lowered:
        category = "ASR_MODEL_CACHE_READ_FAILURE"
    elif "failed to download" in lowered or "connection" in lowered:
        category = "ASR_MODEL_NETWORK_FAILURE"
    elif "ffmpeg" in lowered:
        category = "AUDIO_EXTRACTION_FAILED"
    else:
        category = "ASR_OTHER_RUNTIME_ERROR"
    # Never expose absolute host/container paths, tokens, URLs or secrets.
    safe_message = re.sub(r"https?://\S+", "[URL]", raw)
    safe_message = re.sub(
        r"(?i)(authorization|api[_-]?key|token|secret)\s*[:=]\s*\S+",
        r"\1=[REDACTED]",
        safe_message,
    )
    safe_message = re.sub(r"(?:[A-Za-z]:[\\/]|/)[^\s,;:)]+", "[PATH]", safe_message)
    return HTTPException(
        status_code=503,
        detail={
            "category": category,
            "errorType": type(error).__name__,
            "childReturnCode": exit_code,
            "message": safe_message[:300],
            "audioReviewArtifactPersisted": False,
            "retryRecommendedWithoutRepair": False,
        },
    )




@router.get("/api/v1/media/review/asr-runtime-diagnostics")
def review_audio_asr_runtime_diagnostics():
    # Read-only Linux memory metadata; no model imports or ASR, media untouched.
    from .asr_resource_diagnostics import audio_asr_runtime_diagnostics

    return audio_asr_runtime_diagnostics()



@router.post(
    "/api/v1/media/review/audio-transcript",
    response_model=ReviewAudioTranscriptResponse,
)
def review_artifact_audio_transcript(
    request: ReviewAudioTranscriptRequest,
):
    task_type = "REVIEW_ARTIFACT_AUDIO_TRANSCRIPT"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        artifactId=request.artifactId,
        startTimeSeconds=request.startTimeSeconds,
        endTimeSeconds=request.endTimeSeconds,
        verificationModel=request.verificationModel,
    )

    work_dir: Path | None = None
    try:
        if request.artifactType != "ANALYSIS_PROXY":
            raise HTTPException(
                status_code=400,
                detail="Audio transcript review currently requires ANALYSIS_PROXY",
            )

        path = resolve_review_artifact(
            request.artifactType,
            request.artifactId,
        )
        metadata = _metadata_for(
            request.artifactType,
            request.artifactId,
            path,
        )
        if not metadata.audioPresent:
            raise HTTPException(
                status_code=422,
                detail="Analysis proxy contains no audio stream",
            )

        start = round(float(request.startTimeSeconds), 3)
        end = round(float(request.endTimeSeconds), 3)
        _validate_range(
            start,
            end,
            metadata.durationSeconds,
        )

        cached = _load_full_review_audio_cache(
            metadata,
            request.language,
            request.verificationModel,
        )
        if cached is not None:
            response = _window_from_full_review_cache(
                cached,
                start,
                end,
            )
            complete_media_task(
                task_id,
                task_type,
                task_started_at,
                artifactType=request.artifactType,
                artifactId=request.artifactId,
                startTimeSeconds=start,
                endTimeSeconds=end,
                verificationModel=response.model,
                wordCount=len(response.words),
                cacheHit=True,
            )
            return response

        duration = round(end - start, 3)
        if duration > 45.0:
            raise HTTPException(
                status_code=400,
                detail="Audio transcript review window must be <= 45 seconds",
            )

        work_dir = Path(
            tempfile.mkdtemp(
                prefix=f"review-audio-{uuid.uuid4().hex[:12]}-",
            )
        )
        audio_path = work_dir / "proxy-audio.wav"
        run_command(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                f"{start:.3f}",
                "-i",
                str(path),
                "-t",
                f"{duration:.3f}",
                "-map",
                "0:a:0",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                str(audio_path),
            ],
            "EXTRACT ANALYSIS PROXY AUDIO FOR CAPTION VALIDATION",
        )

        transcript = transcribe_aligned(
            audio_path,
            request.language,
            request.verificationModel,
        )

        response = ReviewAudioTranscriptResponse(
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            startTimeSeconds=start,
            endTimeSeconds=end,
            language=transcript.language,
            model=transcript.model,
            text=transcript.text,
            words=[
                ReviewAudioWord(
                    wordIndex=word.word_index,
                    text=word.text,
                    startTimeSeconds=round(
                        start + word.start_time_seconds,
                        3,
                    ),
                    endTimeSeconds=round(
                        start + word.end_time_seconds,
                        3,
                    ),
                    confidence=word.confidence,
                )
                for word in transcript.words
            ],
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            startTimeSeconds=start,
            endTimeSeconds=end,
            verificationModel=response.model,
            wordCount=len(response.words),
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise _safe_audio_review_failure(exception) from exception
    finally:
        if work_dir is not None:
            shutil.rmtree(work_dir, ignore_errors=True)


@router.post(
    "/api/v1/media/review/audio-transcript-full",
    response_model=ReviewAudioTranscriptResponse,
)
def review_artifact_full_audio_transcript(
    request: ReviewFullAudioTranscriptRequest,
):
    task_type = "REVIEW_ARTIFACT_AUDIO_TRANSCRIPT"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        artifactId=request.artifactId,
        fullEpisode=True,
        verificationModel=request.verificationModel,
    )

    work_dir: Path | None = None
    try:
        if request.artifactType != "ANALYSIS_PROXY":
            raise HTTPException(
                status_code=400,
                detail="Full audio transcript review requires ANALYSIS_PROXY",
            )

        path = resolve_review_artifact(
            request.artifactType,
            request.artifactId,
        )
        metadata = _metadata_for(
            request.artifactType,
            request.artifactId,
            path,
        )
        if not metadata.audioPresent:
            raise HTTPException(
                status_code=422,
                detail="Analysis proxy contains no audio stream",
            )

        cached = _load_full_review_audio_cache(
            metadata,
            request.language,
            request.verificationModel,
        )
        if cached is not None:
            complete_media_task(
                task_id,
                task_type,
                task_started_at,
                artifactType=request.artifactType,
                artifactId=request.artifactId,
                fullEpisode=True,
                verificationModel=cached.model,
                wordCount=len(cached.words),
                cacheHit=True,
            )
            return cached

        work_dir = Path(
            tempfile.mkdtemp(
                prefix=f"review-audio-full-{uuid.uuid4().hex[:12]}-",
            )
        )
        audio_path = work_dir / "proxy-audio-full.wav"
        run_command(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(path),
                "-map",
                "0:a:0",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                str(audio_path),
            ],
            "EXTRACT FULL ANALYSIS PROXY AUDIO FOR CAPTION VALIDATION",
        )

        transcript = transcribe_aligned(
            audio_path,
            request.language,
            request.verificationModel,
        )
        response = ReviewAudioTranscriptResponse(
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            startTimeSeconds=0.0,
            endTimeSeconds=metadata.durationSeconds,
            language=transcript.language,
            model=transcript.model,
            text=transcript.text,
            words=[
                ReviewAudioWord(
                    wordIndex=word.word_index,
                    text=word.text,
                    startTimeSeconds=round(
                        word.start_time_seconds,
                        3,
                    ),
                    endTimeSeconds=round(
                        word.end_time_seconds,
                        3,
                    ),
                    confidence=word.confidence,
                )
                for word in transcript.words
            ],
            cacheHit=False,
        )
        _save_full_review_audio_cache(
            metadata,
            request.language,
            request.verificationModel,
            response,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            fullEpisode=True,
            verificationModel=response.model,
            wordCount=len(response.words),
            cacheHit=False,
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise _safe_audio_review_failure(exception) from exception
    finally:
        if work_dir is not None:
            shutil.rmtree(work_dir, ignore_errors=True)


@router.post(
    "/api/v1/media/review/shots",
    response_model=ReviewShotsResponse,
)
def review_artifact_shots(
    request: ReviewShotsRequest,
):
    task_type = "REVIEW_ARTIFACT_SHOTS"
    task_id, task_started_at = start_media_task(
        task_type,
        artifactType=request.artifactType,
        artifactId=request.artifactId,
        sceneCount=len(request.scenes),
    )

    try:
        path = resolve_review_artifact(
            request.artifactType,
            request.artifactId,
        )
        metadata = _metadata_for(
            request.artifactType,
            request.artifactId,
            path,
        )

        edits: list[ReviewShotEdit] = []
        for scene in request.scenes:
            _validate_range(
                scene.startTimeSeconds,
                scene.endTimeSeconds,
                metadata.durationSeconds,
            )
            decisions = analyze_shots(
                path,
                scene.startTimeSeconds,
                scene.endTimeSeconds,
            )
            edits.extend(
                ReviewShotEdit(
                    sceneOrder=scene.sceneOrder,
                    startTimeSeconds=decision.start_time_seconds,
                    endTimeSeconds=decision.end_time_seconds,
                    framing=decision.framing,
                    motion=decision.motion,
                    faceCount=decision.face_count,
                    focusX=decision.focus_x,
                    confidence=decision.confidence,
                )
                for decision in decisions
            )

        response = ReviewShotsResponse(
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            edits=edits,
        )
        complete_media_task(
            task_id,
            task_type,
            task_started_at,
            artifactType=request.artifactType,
            artifactId=request.artifactId,
            artifactFingerprint=metadata.artifactFingerprint,
            editCount=len(edits),
        )
        return response
    except Exception as exception:
        fail_media_task(
            task_id,
            task_type,
            task_started_at,
            exception,
        )
        raise
