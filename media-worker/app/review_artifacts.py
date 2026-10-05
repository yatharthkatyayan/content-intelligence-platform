from __future__ import annotations

import os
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
    run_command,
    start_media_task,
)
from .whisperx_transcriber import source_fingerprint, transcribe_aligned


router = APIRouter()

ArtifactType = Literal["ANALYSIS_PROXY", "GENERATED_VIDEO"]

ANALYSIS_PROXY_ROOT = Path(
    os.getenv("ANALYSIS_PROXY_ROOT", "/app/analysis-proxy")
).resolve()
GENERATED_VIDEO_ROOT = (
    Path(os.getenv("MEDIA_ROOT", "/app/generated")).resolve()
    / "videos"
).resolve()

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
    sizeBytes: int
    durationSeconds: float
    width: int
    height: int
    frameRate: str
    audioPresent: bool


class ReviewArtifactListResponse(BaseModel):
    artifactType: ArtifactType
    artifacts: list[ReviewArtifactMetadata]


class ReviewFramesRequest(ReviewArtifactRef):
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
    maxSamples: int = Field(default=8, ge=1, le=18)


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


class ReviewAudioTranscriptRequest(ReviewArtifactRef):
    startTimeSeconds: float = Field(ge=0)
    endTimeSeconds: float = Field(gt=0)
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
    if (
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

    return ReviewArtifactMetadata(
        artifactType=artifact_type,
        artifactId=artifact_id,
        artifactFingerprint=source_fingerprint(resolved),
        sizeBytes=resolved.stat().st_size,
        durationSeconds=round(duration, 3),
        width=int(video.get("width") or 0),
        height=int(video.get("height") or 0),
        frameRate=str(video.get("r_frame_rate") or ""),
        audioPresent=any(
            stream.get("codec_type") == "audio"
            for stream in streams
        ),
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
                    base64Data=sample.base64_data,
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

        _validate_range(
            request.startTimeSeconds,
            request.endTimeSeconds,
            metadata.durationSeconds,
        )

        start = round(float(request.startTimeSeconds), 3)
        end = round(float(request.endTimeSeconds), 3)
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
        raise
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
